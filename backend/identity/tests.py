from django.test import SimpleTestCase

from identity.stubs import get_identity_service


class IdentityStubTests(SimpleTestCase):
    def test_stub_user_is_anonymous(self):
        user = get_identity_service().current_user()
        self.assertFalse(user.authenticated)
        self.assertIsNone(user.user_id)

    def test_persona_is_stable_placeholder(self):
        persona = get_identity_service().companion_persona()
        self.assertEqual(persona.name, "阿伴")
        self.assertTrue(persona.constraints)
