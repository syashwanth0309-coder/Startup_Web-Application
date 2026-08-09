from django.urls import path

from . import views

app_name = "media_manager"

urlpatterns = [
    path("", views.GalleryView.as_view(), name="gallery"),
]
