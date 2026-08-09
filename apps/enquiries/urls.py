from django.urls import path

from . import views

app_name = "enquiries"

urlpatterns = [
    path("contact/", views.EnquiryCreateView.as_view(), name="create"),
    path("contact/thank-you/", views.thank_you, name="thank_you"),
    path("panel/enquiries/", views.enquiry_list, name="list"),
    path("panel/enquiries/<int:pk>/", views.enquiry_detail, name="detail"),
    path("panel/enquiries/export/", views.enquiry_export, name="export"),
]
