from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from rooms.signup import signup_view
from rooms import views

urlpatterns = [
    path("", RedirectView.as_view(url="/board/cours1/")),
    path("admin/", admin.site.urls),
    path("accounts/signup/", signup_view, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("board/<str:room>/", views.board),
    path("livekit-token/<str:room>/", views.livekit_token),
]


