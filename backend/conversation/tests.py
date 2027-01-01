from django.contrib.auth.models import User
from django.test import TestCase

from conversation.interfaces import ConversationTurn
from conversation.store import get_conversation_store


class ConversationStoreTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="lin", password="correct-horse")
        self.store = get_conversation_store()

    def test_anonymous_list_is_empty(self):
        self.assertEqual(self.store.list_sessions(None), [])

    def test_signed_in_turns_persist(self):
        session = self.store.create_session(str(self.user.pk))
        saved = self.store.append_turn(
            session.session_id,
            ConversationTurn(role="user", content="你好"),
        )
        self.assertEqual(saved.turns[0].content, "你好")
        loaded = self.store.get_session(session.session_id, user_id=str(self.user.pk))
        self.assertEqual(len(loaded.turns), 1)
