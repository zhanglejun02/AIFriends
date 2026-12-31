from django.urls import path

from memory.views import memory_status

urlpatterns = [
    path("status/", memory_status, name="memory-status"),
]
