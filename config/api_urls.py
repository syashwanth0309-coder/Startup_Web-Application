from django.urls import path

from apps.dashboard import api_views

urlpatterns = [
    path("search/", api_views.admin_search, name="api_search"),
    path("dashboard/stats/", api_views.dashboard_stats, name="api_dashboard_stats"),
]
