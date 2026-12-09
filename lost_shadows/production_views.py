from django.db import connection
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse
from django.views.decorators.http import require_safe
from game.views import music as original_music
from .range_support import byte_range

class ValidateHostMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.get_host()
        return self.get_response(request)

@require_safe
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM game_definition")
            if cursor.fetchone()[0] <= 0:
                raise RuntimeError("Catalogue missing")
    except Exception:
        return JsonResponse({"status": "unavailable"}, status=503)
    response = JsonResponse({"status": "ok"})
    response["Cache-Control"] = "no-store"
    return response

@require_safe
def music(request, track):
    # Preserve the existing authentication, allowlist and path handling.
    source = original_music(request, track)
    if source.status_code != 200 or not hasattr(source, "file_to_stream"):
        return source
    source["Accept-Ranges"] = "bytes"
    header = request.headers.get("Range")
    if not header:
        return source
    file = source.file_to_stream
    size = int(source["Content-Length"])
    try:
        start, end = byte_range(header, size)
    except ValueError:
        source.close()
        response = HttpResponse(status=416)
        response["Content-Range"] = f"bytes */{size}"
        response["Accept-Ranges"] = "bytes"
        return response
    count = end - start + 1
    def chunks():
        try:
            file.seek(start)
            remaining = count
            while remaining:
                chunk = file.read(min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                yield chunk
        finally:
            source.close()
    if request.method == "HEAD":
        source.close()
        response = HttpResponse(status=206, content_type="audio/mpeg")
    else:
        response = StreamingHttpResponse(chunks(), status=206, content_type="audio/mpeg")
        response._resource_closers.append(source.close)
    response["Content-Length"] = str(count)
    response["Content-Range"] = f"bytes {start}-{end}/{size}"
    response["Accept-Ranges"] = "bytes"
    response["Cache-Control"] = "private, no-cache"
    return response
