from django.urls import path

from . import views

app_name = "testimonials"

urlpatterns = [
    path("submit/", views.TestimonialCreateView.as_view(), name="create"),
    path("submit/thank-you/", views.thank_you, name="thank_you"),
    path("panel/testimonials/", views.moderate_list, name="moderate_list"),
    path("panel/testimonials/<int:pk>/<str:action>/", views.moderate_action, name="moderate_action"),
]
