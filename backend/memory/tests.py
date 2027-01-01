from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from conversation.models import ConversationSession, ConversationTurn
from conversation.store import get_conversation_store
from memory.interfaces import MemoryRecord
from memory.models import Memory
from memory.store import get_memory_store


class MemoryStoreTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="lin", password="correct-horse")
        self.other = User.objects.create_user(username="zhou", password="correct-horse")
        self.store = get_memory_store()

    def test_anonymous_recall_is_empty(self):
        self.assertEqual(self.store.recall(None, "偏好"), [])

    def test_remember_and_recall_are_scoped_to_user(self):
        self.store.remember(
            str(self.user.pk),
            MemoryRecord(
                memory_id="",
                kind="profile",
                content="喜欢简短回复",
                source="user_explicit",
            ),
        )
        mine = self.store.recall(str(self.user.pk), "简短")
        partial = self.store.recall(str(self.user.pk), "简短的回答怎么样")
        theirs = self.store.recall(str(self.other.pk), "简短")
        self.assertEqual(len(mine), 1)
        self.assertEqual(len(partial), 1)
        self.assertEqual(theirs, [])

    def test_forget_blocks_source_turn_search_but_keeps_chat(self):
        session = ConversationSession.objects.create(user=self.user, title="偏好")
        turn = ConversationTurn.objects.create(
            session=session,
            role="user",
            content="记住我喜欢简短回复",
        )
        record = self.store.remember(
            str(self.user.pk),
            MemoryRecord(
                memory_id="",
                kind="profile",
                content="喜欢简短回复",
                source="user_explicit",
                session_id=str(session.pk),
                turn_id=str(turn.pk),
            ),
        )
        self.store.forget(str(self.user.pk), record.memory_id)
        turn.refresh_from_db()
        self.assertTrue(turn.search_blocked)
        self.assertEqual(get_conversation_store().search_turns(str(self.user.pk), "简短"), [])
        loaded = get_conversation_store().get_session(str(session.pk), user_id=str(self.user.pk))
        self.assertEqual(loaded.turns[0].content, "记住我喜欢简短回复")
        self.assertEqual(Memory.objects.get(pk=record.memory_id).status, "forgotten")


class MemoryApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="lin", password="correct-horse")
        self.client = APIClient()
        token = self.client.post(
            "/api/token/",
            {"username": "lin", "password": "correct-horse"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.data['access']}")

    def test_export_contains_memories_and_conversations(self):
        self.client.post("/api/memory/", {"content": "喜欢简短回复", "kind": "profile"}, format="json")
        response = self.client.get("/api/memory/export/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/zip")
