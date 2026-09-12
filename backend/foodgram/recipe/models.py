import uuid

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from .constants import (MAX_ATTEMPTS, MAX_LENGTH_INGREDIENT_NAME,
                        MAX_LENGTH_MAIL_LENGTH, MAX_LENGTH_MEASUREMENT_UNIT,
                        MAX_LENGTH_NAME, MAX_LENGTH_NAME_TAG,
                        MAX_LENGTH_RECIPE_NAME, MAX_LENGTH_SHORT_LINK,
                        MAX_LENGTH_SLUG_TAG, MAX_LENGTH_TEXT, MIN_AMOUNT_VALUE,
                        MIN_COOKING_TIME)
from .exception_recipe import ShortCodeGenerationError


class User(AbstractUser):
    email = models.EmailField(
        "почта",
        max_length=MAX_LENGTH_MAIL_LENGTH,
        unique=True,
    )
    first_name = models.CharField(
        "имя", max_length=MAX_LENGTH_NAME)
    last_name = models.CharField(
        "фамилия", max_length=MAX_LENGTH_NAME)
    avatar = models.ImageField("аватар", upload_to="avatars/",
                               null=True, blank=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} {self.username}"

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "пользователи"


class Tag(models.Model):
    name = models.CharField(max_length=MAX_LENGTH_NAME_TAG, unique=True)
    slug = models.SlugField(max_length=MAX_LENGTH_SLUG_TAG, unique=True)

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "теги"

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    name = models.CharField(max_length=MAX_LENGTH_INGREDIENT_NAME, unique=True)
    measurement_unit = models.CharField(max_length=MAX_LENGTH_MEASUREMENT_UNIT)

    class Meta:
        verbose_name = "Ингредиент"
        verbose_name_plural = "ингредиенты"

    def __str__(self):
        return self.name


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(
        "Recipe", on_delete=models.CASCADE,
        related_name="recipe_ingredients",
    )
    ingredients = models.ForeignKey(
        Ingredient, on_delete=models.CASCADE,
        related_name="recipe_ingredients",
    )
    amount = models.PositiveIntegerField(
        validators=[MinValueValidator(MIN_AMOUNT_VALUE)])

    class Meta:
        verbose_name = "Ингредиент в рецепте"
        verbose_name_plural = "ингредиенты в рецепте"
        constraints = [
            models.UniqueConstraint(
                fields=["recipe", "ingredients"],
                name="unique_recipe_ingredient",
            ),
        ]

    def __str__(self):
        return f"{self.recipe.name}: {self.ingredients.name} ({self.amount})"


class Recipe(models.Model):
    pub_date = models.DateTimeField('Дата публикации', auto_now_add=True)
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='recipes')
    name = models.CharField(max_length=MAX_LENGTH_RECIPE_NAME)
    image = models.ImageField(upload_to='recipes_image/')
    text = models.TextField(max_length=MAX_LENGTH_TEXT)
    cooking_time = models.PositiveIntegerField(
        validators=[MinValueValidator(MIN_COOKING_TIME)]
    )
    tags = models.ManyToManyField(Tag, related_name='recipes')
    ingredients = models.ManyToManyField(
        Ingredient, through=RecipeIngredient, related_name='recipes')
    short_code = models.CharField(
        max_length=MAX_LENGTH_SHORT_LINK, unique=True, blank=True)

    class Meta:
        ordering = ('-pub_date',)
        verbose_name = "Рецепт"
        verbose_name_plural = "рецепты"

    def save(self, *args, **kwargs):
        if not self.short_code:
            for _ in range(MAX_ATTEMPTS):
                code = uuid.uuid4().hex[:8]
                if not Recipe.objects.filter(short_code=code).exists():
                    self.short_code = code
                    break
            else:
                raise ShortCodeGenerationError(
                    f"Не удалось сгенерировать код за {MAX_ATTEMPTS} попыток"
                )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class AbstractUserRecipeRelation(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="favorites"
    )
    recipes = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name="favorited_by"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipes"],
                name="unique_user_favorite_recipe",
            ),
        ]
        abstract = True

    def __str__(self):
        return f"{self.user}-{self.recipes.name}"


class Favorite(AbstractUserRecipeRelation):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="favorites"
    )
    recipes = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name="favorited_by"
    )

    class Meta(AbstractUserRecipeRelation.Meta):
        verbose_name = "Избранное"
        verbose_name_plural = "Избранное"


class ShoppingCart(AbstractUserRecipeRelation):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="shopping_cart"
    )
    recipes = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name="in_shopping_cart_of"
    )

    class Meta(AbstractUserRecipeRelation.Meta):
        verbose_name = "Список покупок"
        verbose_name_plural = "Списки покупок"
        # Имя constraint должно отличаться от унаследованного из
        # AbstractUserRecipeRelation (иначе Django check E032).
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipes"],
                name="unique_user_shopping_cart_recipe",
            ),
        ]


class Subscription(models.Model):
    """Подписка пользователя (`user`) на автора (`author`)."""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="subscriptions",
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="subscribers",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Подписка"
        verbose_name_plural = "подписки"

        constraints = [
            models.UniqueConstraint(
                fields=["user", "author"],
                name="unique_user_author_subscription",
            ),
            models.CheckConstraint(
                check=~models.Q(user=models.F("author")),
                name="subscription_no_self_follow",
            ),
        ]

    def clean(self):
        if self.user_id == self.author_id:
            raise ValidationError("Нельзя подписаться на самого себя.")

    def __str__(self):
        return f"{self.user}-{self.author}"
