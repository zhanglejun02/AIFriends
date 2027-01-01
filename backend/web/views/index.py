from pathlib import Path

from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.shortcuts import render
from django.template import TemplateDoesNotExist


def _frontend_dir() -> Path:
    return Path(settings.BASE_DIR) / "static" / "frontend"


def index(request):
    """Serve the built Vue SPA so history-mode frontend routes work."""
    relative = request.path.lstrip("/")
    if relative and ".." not in relative:
        public_path = _frontend_dir() / relative
        if public_path.is_file():
            content_type = "application/octet-stream"
            if relative.endswith(".svg"):
                content_type = "image/svg+xml"
            elif relative.endswith(".png"):
                content_type = "image/png"
            elif relative.endswith(".ico"):
                content_type = "image/x-icon"
            return FileResponse(public_path.open("rb"), content_type=content_type)

    index_path = _frontend_dir() / "index.html"
    if index_path.is_file():
        return FileResponse(index_path.open("rb"), content_type="text/html; charset=utf-8")

    try:
        return render(request, "index.html")
    except TemplateDoesNotExist:
        return HttpResponse(
            "Frontend build not found. Run `npm run build` in frontend/.",
            status=503,
            content_type="text/plain; charset=utf-8",
        )


def favicon(request):
    icon_path = _frontend_dir() / "favicon.ico"
    if not icon_path.is_file():
        return HttpResponse(status=404)
    return FileResponse(icon_path.open("rb"), content_type="image/x-icon")


def frontend_public_file(request, filename: str):
    allowed = {"favicon.svg", "favicon.ico", "mori-app-180.png"}
    if filename not in allowed:
        return HttpResponse(status=404)
    file_path = _frontend_dir() / filename
    if not file_path.is_file():
        return HttpResponse(status=404)
    if filename.endswith(".svg"):
        content_type = "image/svg+xml"
    elif filename.endswith(".png"):
        content_type = "image/png"
    else:
        content_type = "image/x-icon"
    return FileResponse(file_path.open("rb"), content_type=content_type)
