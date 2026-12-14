from django.urls import path
from . import views

app_name = "deals"

urlpatterns = [
    path("", views.DealListView.as_view(), name="list"),
    path("statistics/", views.StatisticsView.as_view(), name="statistics"),
    path("create/", views.DealCreateView.as_view(), name="create"),
    path("<int:deal_id>/", views.DealDetailView.as_view(), name="detail"),
    path("<int:deal_id>/edit/", views.DealUpdateView.as_view(), name="update"),
    path("<int:deal_id>/cancel/", views.DealCancelView.as_view(), name="cancel"),
]
