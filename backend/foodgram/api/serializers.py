from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from recipe.models import Recipe
import base64
from django.core.files.base import ContentFile

User = get_user_model()


class Base64ImageField(serializers.ImageField):
    def to_internal_value(self, data):
        if isinstance(data, str) and data.startswith('data:image'):
            format, imgstr = data.split(';base64,')
            ext = format.split('/')[-1]

            data = ContentFile(base64.b64decode(imgstr), name='temp.' + ext)

        return super().to_internal_value(data)

    def to_representation(self, value):
        if not value:
            return None

        # Если есть request - используем его
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(value.url)

        # Если request нет - строим из настроек
        return value.url


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для отдачи данных пользователя."""
    avatar = Base64ImageField()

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
        try:
            validate_password(attrs["password"])
        except Exception as exc:
            raise serializers.ValidationError(
                {"password": list(exc.messages)}
            )
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class RecipeSerializer(serializers.ModelSerializer):
    image = Base64ImageField()
    # tags = вложенное поле с тегами
    # ingredients = Вложенное поле с ингридиентами
    # "is_favorited": true,
    # "is_in_shopping_cart": true,  и нужно вот это реализовать в API с помощью поля метода
    author = UserSerializer(many=False, read_only=True)

    class Meta:
        model = Recipe
        fields = ('id', 'author', 'ingredients' 'tags',
                  'image', 'name', 'text' 'cooking_time')
        # read_only = ('ingredients' 'tags', 'image',
        #              'name', 'text' 'cooking_time')
