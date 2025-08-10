from __future__ import annotations
import datetime as dt
from dateutil import parser as dtparse
import httpx
from django.conf import settings

def _to_date(value: str | None) -> dt.date | None:
    if not value:
        return None
    try:
        d = dtparse.parse(value)
        return d.date()
    except Exception:
        return None

def event_page_url(event_id: str | int | None) -> str:
    return f"https://www.thesportsdb.com/event/{event_id}" if event_id else "https://www.thesportsdb.com"

class SportsDBClient:
    def __init__(self, key=None, base=None, timeout=20):
        self.key  = key  or settings.SPORTSDB_KEY
        self.base = base or settings.SPORTSDB_BASE
        self.http = httpx.Client(timeout=timeout)

    def events_by_day(self, date_str: str, sport_name: str) -> list[dict]:
        url = f"{self.base}/{self.key}/eventsday.php"
        r = self.http.get(url, params={"d": date_str, "s": sport_name})
        r.raise_for_status()
        data = r.json()
        return data.get("events") or []

    def close(self):
        try:
            self.http.close()
        except Exception:
            pass

def normalize_event(ev: dict, ui_sport_label: str) -> dict:
    name = ev.get("strEvent") or ev.get("strFilename") or "Unknown Event"
    start_date = _to_date(ev.get("strTimestamp") or ev.get("dateEvent"))
    end_date = start_date

    official_url = ev.get("strWebsite") or event_page_url(ev.get("idEvent"))

    streaming_links = ev.get("strVideo") or None
    tournament_image = ev.get("strThumb") or None
    summary = (ev.get("strDescriptionEN") or "").strip()[:300] or "Match information not available."

    return {
        "name": name,
        "sport": ui_sport_label,           
        "level": "International",          # SportsDB doesn’t provide your custom levels
        "start_date": start_date or dt.date.today(),
        "end_date": end_date or (start_date or dt.date.today()),
        "official_url": official_url,
        "streaming_links": streaming_links,
        "tournament_image": tournament_image,
        "summary": summary,
    }
