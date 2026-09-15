from django.contrib import admin

from .models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                     ShoppingCart, Subscription, Tag, User)


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    min_num = 1
    extra = 0
    validate_min = True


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
    search_fields = ('name', 'author__username')
    list_filter = ('tags', )
    inlines = (RecipeIngredientInline, )

    @admin.display(description="Ник автора")
    def author_username(self, obj):
        return obj.author.username

    @admin.display(description="Добавленный в избранное")
    def count_favorite(self, obj):
        return obj.favorite_entries.count()


admin.site.register(Tag)
admin.site.register(Favorite)
admin.site.register(ShoppingCart)
admin.site.register(Subscription)
