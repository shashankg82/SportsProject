
from __future__ import annotations
from celery import shared_task
from celery.utils.log import get_task_logger
from django.db import transaction
from django.utils import timezone
from django.core.cache import cache

from .models import Tournament
from .sportsdb import SportsDBClient, normalize_event

logger = get_task_logger(__name__)
LOCK_TTL = 15 * 60  # 15 minutes

def _acquire(name, ttl): 
    return cache.add(name, "1", ttl)


SPORT_MAP = {
    "Soccer": "Football",
    "Basketball": "Basketball",
    "Tennis": "Tennis",   
    "Volleyball": "Volleyball",
    "Ice Hockey": "Ice Hockey",
    "Cricket": "Cricket",
    "Badminton": "Badminton",
    "Cycling": "Cycling",
    "Swimming": "Swimming",
    "Chess": "Chess",
    "Athletics": "Running",
}

@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5, rate_limit="30/m")
def ingest_sportsdb_today(self):
    lock = "ingest_sportsdb_today"
    if not _acquire(lock, LOCK_TTL):
        logger.info("ingest_sportsdb_today: skipped (lock held)")
        return "skipped"

    date_str = timezone.localdate().isoformat()
    created = updated = 0

    client = SportsDBClient()
    try:
        rows: list[dict] = []
        for sdb_name, ui_label in SPORT_MAP.items():
            try:
                events = client.events_by_day(date_str, sdb_name)
                for ev in events:
                    rows.append(normalize_event(ev, ui_sport_label=ui_label))
            except Exception as e:
                logger.warning(f"SDB fetch failed for {sdb_name}: {e}")

        logger.info(f"ingest_sportsdb_today: fetched {len(rows)} events for {date_str}")

        with transaction.atomic():
            for r in rows:

                qs = Tournament.objects.filter(
                    name=r["name"],
                    sport=r["sport"],
                    start_date=r["start_date"],
                )
                if qs.exists():
                    obj = qs.first()
                    for f, v in r.items():
                        setattr(obj, f, v)
                    obj.save()
                    updated += 1
                else:
                    Tournament.objects.create(**r)
                    created += 1

        msg = f"upserted={len(rows)} (created={created}, updated={updated})"
        logger.info(f"ingest_sportsdb_today: {msg}")
        return msg
    finally:
        client.close()
        cache.delete(lock)
