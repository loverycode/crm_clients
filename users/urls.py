from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path("register/done/", views.RegisterDoneView.as_view(), name="register_done"),

    path("login/", views.CRMFirstLoginView.as_view(), name="login"),
    path("logout/", views.CRMLogoutView.as_view(), name="logout"),

    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("profile/edit/", views.ProfileUpdateView.as_view(), name="profile_edit"),

    path("password_change/", views.CRMPasswordChangeView.as_view(),
         name="password_change"),
    path("password_change/done/", views.CRMPasswordChangeDoneView.as_view(),
         name="password_change_done"),

    path("password_reset/", views.CRMPasswordResetView.as_view(),
         name="password_reset"),
    path("password_reset/done/", views.CRMPasswordResetDoneView.as_view(),
         name="password_reset_done"),
    path("reset/<uidb64>/<token>/", views.CRMPasswordResetConfirmView.as_view(),
         name="password_reset_confirm"),
    path("reset/done/", views.CRMPasswordResetCompleteView.as_view(),
         name="password_reset_complete"),
]
