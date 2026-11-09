from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from drf_extra_fields.fields import Base64ImageField
from rest_framework import serializers

from recipe.models import (Ingredient, Recipe, RecipeIngredient, Subscription,
                           Tag)

User = get_user_model()


class UserAvatarSerializer(serializers.ModelSerializer):
    avatar = Base64ImageField(required=True, allow_null=False)

    class Meta:
        model = User
        fields = ("avatar",)


class TagSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tag
        fields = ("name", "slug", "id")


class IngredientSerializer(serializers.ModelSerializer):

    class Meta:
        model = Ingredient
        fields = ("id", "name", "measurement_unit")


class IngredientInRecipeSerializer(serializers.ModelSerializer):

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
        user = self.context['request'].user
        ingredients = validated_data.pop('ingredients')
        tags = validated_data.pop('tags')
        recipe = Recipe.objects.create(author=user, **validated_data)
        recipe.tags.set(tags)
        RecipeIngredient.objects.bulk_create([
            RecipeIngredient(recipe=recipe, **item) for item in ingredients
        ])
        return recipe

    def to_representation(self, instance):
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

    class Meta:
        model = Recipe
        fields = (
            "id",
            "pub_date",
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

    def get_is_favorited(self, obj):
        return getattr(obj, "is_favorited", False)

    def get_is_in_shopping_cart(self, obj):
        return getattr(obj, "is_in_shopping_cart", False)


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
        recipes = obj.recipes.all()
        request = self.context.get('request')
        if request:
            limit = request.query_params.get('recipes_limit')
            if limit:
                try:
                    limit = int(limit)
                    if limit > 0:
                        recipes = recipes[:limit]
                except (ValueError, TypeError):
                    pass
        return RecipeShortSerializer(
            recipes, many=True, context=self.context,
        ).data


class SubscriptionCreateSerializer(serializers.Serializer):
    author = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
    )

    def validate(self, attrs):
        request = self.context.get("request")
        if not request:
            return attrs
        user = request.user
        author = attrs.get("author")
        if user and author and user == author:
            raise serializers.ValidationError(
                {"author": "Нельзя подписаться на самого себя."}
            )
        return attrs
