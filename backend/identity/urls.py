from django.urls import path

from identity.views import identity_status, me, register

urlpatterns = [
    path("status/", identity_status, name="identity-status"),
    path("register/", register, name="identity-register"),
    path("me/", me, name="identity-me"),
]
