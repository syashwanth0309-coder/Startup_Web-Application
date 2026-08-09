import logging

from .models import AdminAuditLog

logger = logging.getLogger("apps.core")

AUDITED_PREFIXES = ("/panel/",)
SAFE_METHODS = ("GET", "HEAD", "OPTIONS")


class AdminAuditMiddleware:
    """
    Logs admin-panel-changing requests (POST/PUT/PATCH/DELETE under /panel/)
    to both the app logger and the AdminAuditLog table, per spec §31.
    Never logs request bodies (so no passwords/tokens end up in the log).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if (
            request.path.startswith(AUDITED_PREFIXES)
            and request.method not in SAFE_METHODS
            and getattr(request, "user", None)
            and request.user.is_authenticated
        ):
            action = f"{request.method} {request.path}"
            logger.info("admin_action user=%s action=%s status=%s", request.user, action, response.status_code)
            try:
                AdminAuditLog.objects.create(
                    user=request.user,
                    action=action,
                    path=request.path,
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
            except Exception:
                # Never let audit logging break the actual request.
                logger.exception("Failed to write AdminAuditLog entry")

        return response
