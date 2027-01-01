from django.urls import path

from conversation.views import conversation_status, session_detail, session_list

urlpatterns = [
    path("status/", conversation_status, name="conversation-status"),
    path("sessions/", session_list, name="conversation-sessions"),
    path("sessions/<str:session_id>/", session_detail, name="conversation-session-detail"),
]
