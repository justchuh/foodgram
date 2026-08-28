from django.contrib.auth import get_user_model

from djoser.views import UserViewSet as DjoserUserViewSet

from .serializers import UserCreateSerializer, UserSerializer

User = get_user_model()


class UserViewSet(DjoserUserViewSet):
    """Кастомный вьюсет пользователей.

    POST /api/users/            — регистрация по email (создание)
    GET  /api/users/me/         — профиль (наследуется от djoser)
    POST /api/users/set_password/ и т.д. — тоже наследуются.
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        # Для list / retrieve / me / set_password и пр. возвращаем
        # сериализатор, который настроен в DJOSER.SERIALIZERS["user"].
        return super().get_serializer_class()
