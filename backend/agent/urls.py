from django.urls import path

from agent.views import agent_status, agent_turn

urlpatterns = [
    path("status/", agent_status, name="agent-status"),
    path("turn/", agent_turn, name="agent-turn"),
]
