from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для отдачи данных пользователя."""

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "avatar",
        )


class UserCreateSerializer(serializers.ModelSerializer):
    """Регистрация: email, username, пароль, имя, фамилия."""

    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = (
            "email",
            "username",
            "first_name",
            "last_name",
            "password",
        )

    def validate(self, attrs):
        # Прогоняем пароль через валидаторы из settings
        # (MinimumLengthValidator и т.д.) — как это делает djoser.
        try:
            validate_password(attrs["password"])
        except Exception as exc:
            raise serializers.ValidationError(
                {"password": list(exc.messages)}
            )
        return attrs

    def create(self, validated_data):
        # create_user() хеширует пароль — НЕ используй обычный .create(),
        # иначе пароль запишется в БД открытым текстом.
        return User.objects.create_user(**validated_data)