from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from rooms.signup import signup_view
from rooms import views

urlpatterns = [
    path("", views.home, name="home"),
    path("join/", views.join, name="join"),
    path("cours/", views.teacher_home, name="teacher_home"),
    path("suivi-profs/", views.teacher_stats, name="teacher_stats"),
    path("admin/", admin.site.urls),
    path("accounts/signup/", signup_view, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("board/<str:room>/", views.board),
    path("livekit-token/<str:room>/", views.livekit_token),
]


