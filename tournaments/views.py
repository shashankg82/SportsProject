
from django.shortcuts import render
from rest_framework import generics, viewsets
from django_filters.rest_framework import DjangoFilterBackend
import django_filters

from .models import Tournament
from .serializers import TournamentSerializer

def home(request):
    # renders templates/index.html
    return render(request, "index.html")

class TournamentFilter(django_filters.FilterSet):
    sport = django_filters.CharFilter(field_name="sport", lookup_expr="iexact")
    level = django_filters.CharFilter(field_name="level", lookup_expr="iexact")
    start_date = django_filters.DateFilter(field_name="start_date", lookup_expr="gte")
    end_date = django_filters.DateFilter(field_name="end_date", lookup_expr="lte")

    class Meta:
        model = Tournament
        fields = ["sport", "level", "start_date", "end_date"]

class TournamentListAPIView(generics.ListAPIView):
    queryset = Tournament.objects.all().order_by("-start_date")
    serializer_class = TournamentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = TournamentFilter

class TournamentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tournament.objects.all().order_by("-start_date")
    serializer_class = TournamentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = TournamentFilter
