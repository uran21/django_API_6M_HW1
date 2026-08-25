from rest_framework.permissions import BasePermission


class IsModerator(BasePermission):
    message = 'Доступно только модератору (is_staff=True). Создание продуктов (POST) запрещено.'

    def has_permission(self, request, view):
        user = request.user

        if not (user and user.is_authenticated and user.is_staff):
            return False

        if request.method == 'POST':
            return False

        return True
