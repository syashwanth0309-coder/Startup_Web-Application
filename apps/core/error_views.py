"""
Custom error handlers so stack traces / internals are never exposed to
regular visitors (spec §30). The real exception is still logged server-side.
"""
import logging

from django.shortcuts import render

logger = logging.getLogger("apps.core")


def bad_request(request, exception=None):
    return render(request, "errors/400.html", status=400)


def permission_denied(request, exception=None):
    return render(request, "errors/403.html", status=403)


def page_not_found(request, exception=None):
    return render(request, "errors/404.html", status=404)


def server_error(request):
    logger.error("Unhandled server error on path=%s", request.path)
    return render(request, "errors/500.html", status=500)
