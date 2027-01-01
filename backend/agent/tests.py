from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from agent.interfaces import ModelRequest
from agent.stubs import ModelProviderNotConfigured, get_agent_runtime, get_model_provider
from identity.interfaces import CompanionPersona, UserIdentity
from conversation.store import get_conversation_store
from memory.models import Memory


class AgentRuntimeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="lin", password="correct-horse")
        self.client = APIClient()

    def test_provider_refuses_to_call_a_model(self):
        request = ModelRequest(
            persona=CompanionPersona("mori", "私人同伴", "安静", ()),
            user=UserIdentity(None, "未登录", False),
            history=(),
            memories=(),
            tools=(),
            user_message="你好",
        )
        with self.assertRaises(ModelProviderNotConfigured):
            get_model_provider().complete(request)

    def test_anonymous_turn_is_not_persisted(self):
        response = self.client.post("/api/agent/turn/", {"message": "你好"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["persisted"])
        self.assertEqual(response.data["reply"], "")

    def test_signed_in_remember_command_writes_memory(self):
        token = self.client.post(
            "/api/token/",
            {"username": "lin", "password": "correct-horse"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.data['access']}")
        response = self.client.post(
            "/api/agent/turn/",
            {"message": "记住我更喜欢简短的回答"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["persisted"])
        self.assertIn("我记住了", response.data["reply"])
        self.assertTrue(
            Memory.objects.filter(user=self.user, content="我更喜欢简短的回答", status="active").exists()
        )

    def test_runtime_saves_ordinary_turn_without_faking_a_model_reply(self):
        result = get_agent_runtime().run_turn("draft", "今晚想聊什么", user_id=str(self.user.pk))
        self.assertTrue(result.persisted)
        self.assertEqual(result.reply, "")
        self.assertIn("已经记下", result.detail)

    def test_forget_blocks_source_search_but_chat_stays_readable(self):
        runtime = get_agent_runtime()
        remembered = runtime.run_turn("draft", "记住我更喜欢简短的回答", user_id=str(self.user.pk))
        session_id = remembered.session_id
        recalled = runtime.run_turn(session_id, "简短的回答怎么样", user_id=str(self.user.pk))
        self.assertIn("我记得", recalled.detail)
        forgotten = runtime.run_turn(session_id, "忘掉简短的回答", user_id=str(self.user.pk))
        self.assertIn("相关原文不会再被检索", forgotten.reply)
        hits = get_conversation_store().search_turns(str(self.user.pk), "记住我更喜欢简短的回答")
        self.assertFalse(any(item["content"] == "记住我更喜欢简短的回答" for item in hits))
        loaded = get_conversation_store().get_session(session_id, user_id=str(self.user.pk))
        self.assertTrue(any(turn.content == "记住我更喜欢简短的回答" for turn in loaded.turns))
        self.assertTrue(any(turn.search_blocked for turn in loaded.turns))
        self.assertFalse(Memory.objects.filter(user=self.user, status="active").exists())
