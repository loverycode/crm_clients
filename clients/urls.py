from django.urls import path

from . import views

app_name = "clients"

urlpatterns = [
    path("", views.ClientListView.as_view(), name="list"),
    path("managers/", views.ManagerLoadView.as_view(), name="managers_load"),
    path("<slug:slug>/", views.ClientDetailView.as_view(), name="detail"),
]
