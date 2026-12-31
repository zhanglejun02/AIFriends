from django.test import SimpleTestCase

from tools.interfaces import ToolSpec
from tools.stubs import ToolNotReady, get_permission_policy, get_tool_registry


class ToolsStubTests(SimpleTestCase):
    def test_registry_is_empty(self):
        self.assertEqual(get_tool_registry().list_tools(), [])

    def test_execute_refuses_to_pretend(self):
        with self.assertRaises(ToolNotReady):
            get_tool_registry().execute("search", {})

    def test_side_effect_tool_requires_user(self):
        tool = ToolSpec(
            name="write_file",
            description="写入文件",
            side_effects=True,
            parameters={},
        )
        decision = get_permission_policy().decide(tool, {})
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_user)
