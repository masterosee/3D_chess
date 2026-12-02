from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from rooms import views

urlpatterns = [
    path("", RedirectView.as_view(url="/board/cours1/")),
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("board/<str:room>/", views.board),
]

