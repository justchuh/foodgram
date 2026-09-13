import django_filters
from django_filters.rest_framework import FilterSet
from django_filters.widgets import BooleanWidget
from rest_framework.filters import SearchFilter

from recipe.models import Recipe, Tag


class RecipeFilter(FilterSet):
    is_favorited = django_filters.BooleanFilter(
        method="filter_is_favorited",
        widget=BooleanWidget,
    )
    is_in_shopping_cart = django_filters.BooleanFilter(
        method="filter_is_in_shopping_cart",
        widget=BooleanWidget,
    )
    tags = django_filters.ModelMultipleChoiceFilter(
        field_name="tags__slug",
        to_field_name="slug",
        queryset=Tag.objects.all(),
        conjoined=False,
        distinct=True,
    )

    class Meta:
        model = Recipe
        fields = ('author', 'tags')

    def _current_user(self):
        request = self.request
        if request is None or request.user.is_anonymous:
            return None
        return request.user

    def filter_is_favorited(self, queryset, name, value):
        user = self._current_user()
        if user is None:
            return queryset.none() if value else queryset
        if value:
            return queryset.filter(favorite_entries__user=user).distinct()
        return queryset.exclude(favorite_entries__user=user).distinct()

    def filter_is_in_shopping_cart(self, queryset, name, value):
        user = self._current_user()
        if user is None:
            return queryset.none() if value else queryset
        if value:
            return queryset.filter(shoppingcart_entries__user=user).distinct()
        return queryset.exclude(shoppingcart_entries__user=user).distinct()


class IngredientSearchFilter(SearchFilter):
    """Поиск не по ?search а по ?name= по ТЗ."""
    search_param = "name"
