from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from tools.stubs import get_permission_policy, get_tool_registry


@api_view(["GET"])
@permission_classes([AllowAny])
def tools_status(request):
    tools = get_tool_registry().list_tools()
    policy = get_permission_policy()
    return Response(
        {
            "module": "tools",
            "ready": False,
            "stub": True,
            "detail": "工具注册表为空。没有可执行能力，权限策略会拒绝每一次调用。",
            "tools": [
                {
                    "name": item.name,
                    "description": item.description,
                    "side_effects": item.side_effects,
                }
                for item in tools
            ],
            "permissions": {
                "ready": False,
                "stub": True,
                "policy": policy.__class__.__name__,
            },
        }
    )
