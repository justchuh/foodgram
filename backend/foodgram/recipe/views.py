from django.db.models import Prefetch
from rest_framework import viewsets

from api.serializers import RecipeSerializer
from .models import Favorite, Recipe, ShoppingCart


class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Recipe.objects.select_related("author").prefetch_related(
            "tags",
            "ingredients__ingredient",
        )
        if user.is_authenticated:
            qs = qs.prefetch_related(
                Prefetch(
                    "favorited_by",
                    queryset=Favorite.objects.filter(user=user),
                ),
                Prefetch(
                    "in_shopping_cart_of",
                    queryset=ShoppingCart.objects.filter(user=user),
                ),
            )
        return qs
