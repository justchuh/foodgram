from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageDraw

from recipe.models import Ingredient, Recipe, RecipeIngredient, Tag

User = get_user_model()

# Цвета PNG-заглушек (фон, акцент) по имени файла без расширения
PLACEHOLDER_COLORS = {
    "omlet": ("#fff6e5", "#f7c948"),
    "pasta": ("#fff6e5", "#c0392b"),
}

AUTHOR_EMAIL = "author@test.ru"
AUTHOR_USERNAME = "testuser"
AUTHOR_PASSWORD = "TestPassword123"
AUTHOR_FIRST_NAME = "Тест"
AUTHOR_LAST_NAME = "Тестов"

TAGS = [
    ("Завтрак", "breakfast"),
    ("Обед", "lunch"),
    ("Ужин", "dinner"),
]

RECIPES = [
    {
        "name": "Омлет с сыром",
        "text": "Взбить яйца, добавить сыр и обжарить на сковороде.",
        "cooking_time": 15,
        "image": "recipes_image/omlet.png",
        "tag_slugs": ("breakfast", "lunch"),
        "ingredients": (
            ("яйца куриные", 200),
            ("сыр", 80),
            ("соль", 3),
        ),
    },
    {
        "name": "Паста карбонара",
        "text": "Отварить макароны, обжарить бекон и смешать со сливками.",
        "cooking_time": 30,
        "image": "recipes_image/pasta.png",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("макароны", 200),
            ("бекон", 150),
            ("сливки", 100),
            ("пармезан", 40),
            ("соль", 5),
            ("перец черный молотый", 2),
        ),
    },
]


class Command(BaseCommand):
    """Создаёт 3 тега и 2 рецепта (с ингредиентами) для проверки API."""

    help = (
        "Создаёт пользователя-автора, 3 тега и 2 рецепта "
        "с привязкой тегов и ингредиентов."
    )

    def handle(self, *args, **options):
        author = self._get_or_create_author()
        tag_map = self._get_or_create_tags()
        self._get_or_create_recipes(author, tag_map)

        self.stdout.write(self.style.SUCCESS(
            "Готово!\n"
            f"  автор:    {author.email}\n"
            f"  теги:     {', '.join(tag_map)}\n"
            f"  рецепты:  {', '.join(r['name'] for r in RECIPES)}\n"
        ))

    def _get_or_create_author(self):
        author = User.objects.filter(email=AUTHOR_EMAIL).first()
        if author is None:
            author = User.objects.create_user(
                email=AUTHOR_EMAIL,
                username=AUTHOR_USERNAME,
                first_name=AUTHOR_FIRST_NAME,
                last_name=AUTHOR_LAST_NAME,
                password=AUTHOR_PASSWORD,
            )
            self.stdout.write(
                f"Создан пользователь-автор: {AUTHOR_EMAIL}\n"
            )
        return author

    def _get_or_create_tags(self):
        tag_map = {}
        for name, slug in TAGS:
            tag, created = Tag.objects.get_or_create(
                slug=slug, defaults={"name": name})
            if created:
                self.stdout.write(f"Создан тег: {name} ({slug})\n")
            tag_map[slug] = tag
        return tag_map

    def _get_or_create_recipes(self, author, tag_map):
        for spec in RECIPES:
            self._ensure_image(spec["image"])
            recipe = Recipe.objects.filter(name=spec["name"]).first()
            if recipe is None:
                recipe = Recipe.objects.create(
                    author=author,
                    name=spec["name"],
                    text=spec["text"],
                    cooking_time=spec["cooking_time"],
                    image=spec["image"],
                )
                self.stdout.write(f"Создан рецепт: {spec['name']}\n")
            else:
                self.stdout.write(
                    f"Рецепт уже есть, пропускаю: {spec['name']}\n")

            recipe.tags.set(
                [tag_map[slug]
                 for slug in spec["tag_slugs"] if slug in tag_map]
            )

            self._attach_ingredients(recipe, spec["ingredients"])

    def _attach_ingredients(self, recipe, ingredients):
        for name, amount in ingredients:
            ingredient = Ingredient.objects.filter(name=name).first()
            if ingredient is None:
                raise CommandError(
                    f"Ингредиент '{name}' не найден в базе. "
                    "Сначала выполните команду import_ingredients."
                )
            _, created = RecipeIngredient.objects.get_or_create(
                recipe=recipe, ingredients=ingredient,
                defaults={"amount": amount},
            )
            if created:
                self.stdout.write(
                    f"  + {name} ({amount} г) в рецепт '{recipe.name}'\n"
                )

    def _ensure_image(self, rel_path):
        """Создаёт простую PNG-заглушку в MEDIA_ROOT, если файла нет.

        Именованный том media наполняется содержимым образа только при
        первом монтировании, поэтому изображения демо-рецептов надёжнее
        генерировать при старте, а не хранить в репозитории.
        """
        dest = Path(settings.MEDIA_ROOT) / rel_path
        if dest.is_file():
            return
        bg, accent = PLACEHOLDER_COLORS.get(
            Path(rel_path).stem, ("#f2f2f2", "#9e9e9e"))
        img = Image.new("RGB", (640, 640), bg)
        draw = ImageDraw.Draw(img)
        draw.ellipse([170, 170, 470, 470], fill=accent)
        dest.parent.mkdir(parents=True, exist_ok=True)
        img.save(dest)
        self.stdout.write(f"Сгенерирована заглушка: {dest}")
