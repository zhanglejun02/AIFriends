from django.urls import path

from identity.views import identity_status

urlpatterns = [
    path("status/", identity_status, name="identity-status"),
]
