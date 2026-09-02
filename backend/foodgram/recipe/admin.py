from django.contrib import admin
from .models import (
    User,
    Tag,
    Ingredient,
    RecipeIngredient,
    Recipe,
    Favorite,
    ShoppingCart,
    Subscription
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "email", "username", "first_name", "last_name")
    search_fields = ('email', 'username')


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'measurement_unit')
    search_fields = ('name', )


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('name', 'author_username', 'count_favorite')
    search_fields = ('author_username', 'name')
    list_filter = ('tags', )

    @admin.display(description="Ник автора")
    def author_username(self, obj):
        return obj.author.username

    @admin.display(description="Добавленный в избранное")
    def count_favorite(self, obj):
        return obj.favorited_by.count()


admin.site.register(Tag)
admin.site.register(RecipeIngredient)
admin.site.register(Favorite)
admin.site.register(ShoppingCart)
admin.site.register(Subscription)
