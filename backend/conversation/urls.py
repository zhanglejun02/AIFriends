from django.urls import path

from conversation.views import conversation_status

urlpatterns = [
    path("status/", conversation_status, name="conversation-status"),
]
