from django.test import SimpleTestCase

from conversation.interfaces import ConversationTurn
from conversation.stubs import ConversationNotReady, get_conversation_store


class ConversationStubTests(SimpleTestCase):
    def test_list_is_empty(self):
        self.assertEqual(get_conversation_store().list_sessions(None), [])

    def test_append_refuses_to_pretend(self):
        with self.assertRaises(ConversationNotReady):
            get_conversation_store().append_turn(
                "demo",
                ConversationTurn(role="user", content="你好"),
            )
