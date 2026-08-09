from urllib.parse import urlparse

from .models import PageView

EXCLUDED_PREFIXES = ("/panel/", "/admin/", "/static/", "/media/", "/api/")


class PageViewMiddleware:
    """Logs a lightweight PageView row for public GET requests only."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if (
            request.method == "GET"
            and response.status_code == 200
            and not request.path.startswith(EXCLUDED_PREFIXES)
        ):
            referrer = request.META.get("HTTP_REFERER", "")
            domain = urlparse(referrer).netloc if referrer else ""
            try:
                PageView.objects.create(path=request.path, referrer_domain=domain)
            except Exception:
                pass  # analytics must never break the response

        return response
