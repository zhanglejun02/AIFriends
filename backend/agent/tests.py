from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory

from agent.interfaces import ModelRequest
from agent.stubs import ModelProviderNotConfigured, get_agent_runtime, get_model_provider
from agent.views import agent_status, agent_turn
from identity.stubs import get_identity_service


class AgentStubTests(SimpleTestCase):
    def test_provider_refuses_to_call_a_model(self):
        identity = get_identity_service()
        request = ModelRequest(
            persona=identity.companion_persona(),
            user=identity.current_user(),
            history=(),
            memories=(),
            tools=(),
            user_message="你好",
        )
        with self.assertRaises(ModelProviderNotConfigured):
            get_model_provider().complete(request)

    def test_runtime_returns_honest_stub_result(self):
        result = get_agent_runtime().run_turn("draft", "今晚想聊什么")
        self.assertTrue(result.stub)
        self.assertEqual(result.reply, "")
        self.assertIn("没有发给模型", result.detail)

    def test_status_endpoint_lists_stub_modules(self):
        factory = APIRequestFactory()
        response = agent_status(factory.get("/api/agent/status/"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["stub"])
        names = [item["module"] for item in response.data["modules"]]
        self.assertEqual(
            names,
            ["identity", "conversation", "memory", "tools", "permissions", "agent"],
        )

    def test_turn_endpoint_does_not_fake_a_reply(self):
        factory = APIRequestFactory()
        response = agent_turn(
            factory.post("/api/agent/turn/", {"message": "你好"}, format="json")
        )
        self.assertEqual(response.status_code, 503)
        self.assertTrue(response.data["stub"])
        self.assertEqual(response.data["reply"], "")
