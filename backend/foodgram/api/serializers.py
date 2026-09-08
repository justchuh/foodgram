from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from rest_framework import serializers
from recipe.models import (
    Recipe, Tag, Ingredient,
    RecipeIngredient, Subscription,
)
from recipe.constants import MAX_LENGTH_AVATARNAME
import base64
import uuid
from django.core.files.base import ContentFile

User = get_user_model()


class Base64ImageField(serializers.ImageField):
    def to_internal_value(self, data):
        if isinstance(data, str) and data.startswith("data:image"):
            format, imgstr = data.split(";base64,")
            ext = format.split("/")[-1]
            new_name = uuid.uuid4().hex[:MAX_LENGTH_AVATARNAME] + "."

            data = ContentFile(base64.b64decode(imgstr), name=new_name + ext)

        return super().to_internal_value(data)

    def to_representation(self, value):
        if not value:
            return None

        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(value.url)

        return value.url


class UserAvatarSerializer(serializers.ModelSerializer):
    avatar = Base64ImageField()

    class Meta:
        model = User
        fields = ("avatar",)


class TagSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tag
        fields = ("name", "slug", "id")


class IngredientSerializer(serializers.ModelSerializer):
    """Сериализатор одиночного ингредиента (для /api/ingredients/)."""

    class Meta:
        model = Ingredient
        fields = ("id", "name", "measurement_unit")


class IngredientInRecipeSerializer(serializers.ModelSerializer):
    """Ингредиент внутри рецепта: базовые поля + amount.

    Работает на through-модели RecipeIngredient, поэтому amount
    доступен как обычное поле, а name/measurement_unit берутся
    из связанного объекта Ingredient.
    """
    id = serializers.IntegerField(
        source="ingredients.id", read_only=True)
    name = serializers.CharField(
        source="ingredients.name", read_only=True)
    measurement_unit = serializers.CharField(
        source="ingredients.measurement_unit", read_only=True)

    class Meta:
        model = RecipeIngredient
        fields = ("id", "name", "measurement_unit", "amount")


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для отдачи данных пользователя."""

    avatar = Base64ImageField()
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "avatar",
            "is_subscribed",
        )

    def get_is_subscribed(self, obj):
        request = self.context.get("request")
        if request is None or request.user.is_anonymous:
            return False
        return Subscription.objects.filter(
            user=request.user, author=obj).exists()


class UserCreateSerializer(serializers.ModelSerializer):
    """Регистрация: email, username, пароль, имя, фамилия."""

    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = (
            "id",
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
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class RecipeShortSerializer(serializers.ModelSerializer):
    image = Base64ImageField()

    class Meta:
        model = Recipe
        fields = (
            'id', 'name', 'image', 'cooking_time'
        )


class RecipeIngredientWriteSerializer(serializers.Serializer):
    id = serializers.PrimaryKeyRelatedField(
        queryset=Ingredient.objects.all()
    )
    amount = serializers.IntegerField(min_value=1)

    def to_internal_value(self, data):
        ret = super().to_internal_value(data)
        ret['ingredients'] = ret.pop('id')
        return ret


# class IngredientInRecipeSerializer(serializers.ModelSerializer):
#     id = serializers.IntegerField(source="ingredients.id", read_only=True)
#     name = serializers.CharField(source="ingredients.name", read_only=True)
#     measurement_unit = serializers.CharField(
#         source="ingredients.measurement_unit", read_only=True)

#     class Meta:
#         model = RecipeIngredient
#         fields = ("id", "name", "measurement_unit", "amount")


class RecipeCreateSerializer(serializers.ModelSerializer):
    image = Base64ImageField()
    ingredients = RecipeIngredientWriteSerializer(
        many=True, allow_empty=False
    )
    tags = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Tag.objects.all(), allow_empty=False
    )

    class Meta:
        model = Recipe
        fields = ('id', 'ingredients', 'tags', 'image',
                  'name', 'text', 'cooking_time', 'author')
        read_only_fields = ('id', 'author')

    def validate(self, attrs):
        # На PATCH/PUT поля ingredients и tags обязательны.
        if self.instance is not None:
            if 'ingredients' not in attrs:
                raise serializers.ValidationError(
                    {"ingredients": "Обязательное поле."}
                )
            if 'tags' not in attrs:
                raise serializers.ValidationError(
                    {"tags": "Обязательное поле."}
                )

        ingredients = attrs.get('ingredients', [])
        tags = attrs.get('tags', [])

        ingredient_ids = [item["ingredients"].pk for item in ingredients]
        if len(ingredient_ids) != len(set(ingredient_ids)):
            raise serializers.ValidationError(
                {"ingredients": "Ингредиенты не должны повторяться."}
            )
        if len(tags) != len({tag.id for tag in tags}):
            raise serializers.ValidationError(
                {"tags": "Теги не должны повторяться."}
            )
        return attrs

    def create(self, validated_data):
        ingredients = validated_data.pop('ingredients')
        tags = validated_data.pop('tags')
        recipe = Recipe.objects.create(**validated_data)
        recipe.tags.set(tags)
        RecipeIngredient.objects.bulk_create([
            RecipeIngredient(recipe=recipe, **item) for item in ingredients
        ])
        return recipe

    def to_representation(self, instance):
        # Ответ создания/обновления должен быть полной структурой RecipeList.
        return RecipeSerializer(instance, context=self.context).data

    def update(self, instance, validated_data):
        ingredients = validated_data.pop('ingredients')
        tags = validated_data.pop('tags', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        try:
            with transaction.atomic():
                instance.save()
                if tags is not None:
                    instance.tags.set(tags)
                instance.recipe_ingredients.all().delete()
                RecipeIngredient.objects.bulk_create([
                    RecipeIngredient(
                        recipe=instance, **item) for item in ingredients
                ])
        except IntegrityError:
            raise serializers.ValidationError(
                {"ingredients": "Ингредиенты не должны повторяться."}
            )
        return instance


class RecipeSerializer(serializers.ModelSerializer):
    image = Base64ImageField()
    tags = TagSerializer(many=True)
    ingredients = IngredientInRecipeSerializer(
        many=True, source="recipe_ingredients")
    is_favorited = serializers.SerializerMethodField()
    is_in_shopping_cart = serializers.SerializerMethodField()
    author = UserSerializer(many=False, read_only=True)
    # amount = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = (
            "id",
            "author",
            "ingredients",
            "tags",
            "image",
            "name",
            "text",
            "cooking_time",
            "is_favorited",
            "is_in_shopping_cart",
        )
        read_only_fields = ("id", "image", "author")

    # def get_amount(self, obj):
    #     return obj.recipe_ingredients

    def get_is_favorited(self, obj):
        request = self.context.get("request")
        if request is None or request.user.is_anonymous:
            return False
        return obj.favorited_by.filter(user=request.user).exists()

    def get_is_in_shopping_cart(self, obj):
        request = self.context.get("request")
        if request is None or request.user.is_anonymous:
            return False
        return obj.in_shopping_cart_of.filter(user=request.user).exists()


class AuthorSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()
    recipes_count = serializers.SerializerMethodField()
    avatar = Base64ImageField(read_only=True)
    recipes = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('email', 'id', 'username', 'first_name',
                  'last_name', 'is_subscribed', 'recipes',
                  'recipes_count', 'avatar')

    def get_is_subscribed(self, obj):
        request = self.context.get("request")
        if request is None or request.user.is_anonymous:
            return False
        return Subscription.objects.filter(
            user=request.user, author=obj).exists()

    def get_recipes_count(self, obj):
        return obj.recipes.count()

    def get_recipes(self, obj):
        # request = self.context.get("request")
        recipes = obj.recipes.all()
        limit = self.context.get('recipes_limit')
        if limit:
            try:
                recipes = recipes[:int(limit)]
            except (TypeError, ValueError):
                pass
        return RecipeShortSerializer(
            recipes,
            many=True,
            context=self.context,
        ).data
