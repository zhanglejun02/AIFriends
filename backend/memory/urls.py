from django.urls import path

from memory.views import (
    memory_confirm,
    memory_detail,
    memory_export,
    memory_list,
    memory_settings,
    memory_status,
)

urlpatterns = [
    path("status/", memory_status, name="memory-status"),
    path("settings/", memory_settings, name="memory-settings"),
    path("export/", memory_export, name="memory-export"),
    path("", memory_list, name="memory-list"),
    path("<str:memory_id>/", memory_detail, name="memory-detail"),
    path("<str:memory_id>/confirm/", memory_confirm, name="memory-confirm"),
]
