from django.urls import path

from tools.views import tools_status

urlpatterns = [
    path("status/", tools_status, name="tools-status"),
]
