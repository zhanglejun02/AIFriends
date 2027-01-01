from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from identity.services import get_identity_service


class IdentityTests(TestCase):
    def test_anonymous_user_has_no_id(self):
        user = get_identity_service().current_user()
        self.assertFalse(user.authenticated)
        self.assertIsNone(user.user_id)

    def test_persona_is_stable(self):
        persona = get_identity_service().companion_persona()
        self.assertEqual(persona.name, "mori")
        self.assertTrue(persona.constraints)

    def test_register_and_me(self):
        client = APIClient()
        response = client.post(
            "/api/identity/register/",
            {
                "username": "lin",
                "password": "correct-horse",
                "password_confirm": "correct-horse",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username="lin").exists())
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        me = client.get("/api/identity/me/")
        self.assertEqual(me.status_code, 200)
        self.assertTrue(me.data["authenticated"])
        self.assertEqual(me.data["display_name"], "lin")
