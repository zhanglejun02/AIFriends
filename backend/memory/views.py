from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from memory.stubs import get_memory_store


@api_view(["GET"])
@permission_classes([AllowAny])
def memory_status(request):
    recalled = get_memory_store().recall(user_id=None, query="")
    return Response(
        {
            "module": "memory",
            "ready": False,
            "stub": True,
            "detail": "记忆层尚未接通。不会写入、检索或遗忘任何内容。",
            "records": [
                {
                    "memory_id": item.memory_id,
                    "kind": item.kind,
                    "content": item.content,
                    "source": item.source,
                }
                for item in recalled
            ],
        }
    )
