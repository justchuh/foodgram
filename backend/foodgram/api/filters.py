import django_filters
from django_filters.rest_framework import FilterSet

from recipe.models import Recipe


class RecipeFilter(FilterSet):
    is_favorited = django_filters.BooleanFilter(
        method="filter_is_favorited",
    )
    is_in_shopping_cart = django_filters.BooleanFilter(
        method="filter_is_in_shopping_cart",
    )
    author = django_filters.NumberFilter(field_name="author_id")
    tags = django_filters.CharFilter(method="filter_tags")

    class Meta:
        model = Recipe
        fields = ()

    def filter_is_favorited(self, queryset, name, value):
        request = self.request
        if request is None or request.user.is_anonymous:
            return queryset.none() if value else queryset
        if value:
            return queryset.filter(
                favorited_by__user=request.user
            ).distinct()
        return queryset.exclude(
            favorited_by__user=request.user
        )

    def filter_is_in_shopping_cart(self, queryset, name, value):
        request = self.request
        if request is None or request.user.is_anonymous:
            return queryset.none() if value else queryset
        if value:
            return queryset.filter(
                in_shopping_cart_of__user=request.user
            ).distinct()
        return queryset.exclude(
            in_shopping_cart_of__user=request.user
        )

    def filter_tags(self, queryset, name, value):
        if self.request is None:
            return queryset

        slugs = [
            item.strip()
            for raw in self.request.query_params.getlist('tags')
            for item in raw.split(',')
            if item.strip()
        ]
        if not slugs:
            return queryset
        return queryset.filter(tags__slug__in=slugs).distinct()
