import django_filters
from .models import Tournament

class TournamentFilter(django_filters.FilterSet):
    start_date = django_filters.DateFilter(field_name="start_date", lookup_expr="gte")
    end_date   = django_filters.DateFilter(field_name="start_date", lookup_expr="lte")  # end bounds start_date

    class Meta:
        model = Tournament
        fields = ["sport", "level", "start_date", "end_date"]