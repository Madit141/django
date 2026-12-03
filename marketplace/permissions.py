import time
from rest_framework.permissions import BasePermission, SAFE_METHODS


class TOTPRequiredForEdit(BasePermission):
    message = "Для редактирования необходимо пройти двойную аутентификацию (2FA)"

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        activated = request.session.get("totp_activated", False)
        timeout = request.session.get("totp_timeout", 0)

        if not activated or time.time() > timeout:
            request.session["totp_activated"] = False
            return False

        return True