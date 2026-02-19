from django.urls import path
from . import views

urlpatterns = [
    path("collect/", views.collect),
    path("gtag.js", views.gtag_js),
    path("dashboard/", views.dashboard),
]
