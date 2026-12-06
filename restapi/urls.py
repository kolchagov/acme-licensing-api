from django.urls import path

from restapi.views import (
    ListCustomerView,
    ListEventView,
    LicenseValidateView,
    ListLicenseView,
    ListProductView,
    TrialDetailView,
    TrialCheckView,
)

urlpatterns = [
    path("products/", ListProductView.as_view(), name="products-all"),
    path("customers/", ListCustomerView.as_view(), name="customers-all"),
    path("trial-check/<str:sn>", TrialCheckView.as_view(), name="trial-check-by-sn"),
    path("trial-detail/<int:pk>/", TrialDetailView.as_view(), name="trial-api-detail"),
    path("licenses/", ListLicenseView.as_view(), name="licenses-all"),
    path("licenses/validate/", LicenseValidateView.as_view(), name="license-validate"),
    path("events/", ListEventView.as_view(), name="events-all"),
]
