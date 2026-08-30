from django.db.models import Prefetch, Sum
from rest_framework.filters import SearchFilter
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from recipe.models import Favorite, Recipe, ShoppingCart, Tag, Ingredient, ShoppingCart, RecipeIngredient
from api.serializers import RecipeSerializer, TagSerializer, IngredientSerializer
from django.urls import reverse
from django.shortcuts import get_object_or_404
from django.views.generic import RedirectView
from django.http import HttpResponse
from djoser.views import UserViewSet as DjoserViewSet
from .serializers import UserAvatarSerializer, RecipeShortSerializer
from .csv_export import export_ingredients_to_csv


class UserViewSet(DjoserViewSet):
    @action(detail=False, methods=['put', 'delete'], url_path='me/avatar',
            permission_classes=[IsAuthenticated, ])
    def avatar(self, request):
        user = self.request.user
        if request.method == "DELETE":
            user.avatar.delete(save=True)
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = UserAvatarSerializer(
            user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            UserAvatarSerializer(user).data, status=status.HTTP_200_OK
        )


class RecipeShortRedirectView(RedirectView):
    permanent = False

    def get_redirect_url(self, short_code, *args, **kwargs):
        recipe = get_object_or_404(Recipe, short_code=short_code)
        return f"/recipes/{recipe.pk}/"


class RecipeViewSet(viewsets.ModelViewSet):
    serializer_class = RecipeSerializer
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        user = self.request.user
        queryset = Recipe.objects.prefetch_related(
            "tags",
            "ingredients",
        )
        if user.is_authenticated:
            queryset = queryset.prefetch_related(
                Prefetch(
                    "favorited_by",
                    queryset=Favorite.objects.filter(user=user),
                ),
                Prefetch(
                    "in_shopping_cart_of",
                    queryset=ShoppingCart.objects.filter(user=user),
                ),
            )
        return queryset

    def perform_create(self, serializer):
        return serializer.save(author=self.request.user)

    @action(detail=True, methods=["get", ], url_path='get-link')
    def get_link(self, request, pk=None):
        recipe = get_object_or_404(Recipe, pk=pk)
        short_url = reverse('recipe_short_redirect', kwargs={
                            'short_code': recipe.short_code})
        return Response({
            'short-link': request.bubild_absolute_uri(short_url),
        })

    @action(detail=True, methods=['post', 'delete'], url_path='favorite')
    def manage_favorite(self, request, pk=None):
        recipe = get_object_or_404(Recipe, pk=pk)
        current_user = request.user

        if request.method == 'DELETE':
            deleted, _ = Favorite.objects.filter(
                user=current_user, recipe=recipe
            ).delete()
            if deleted == 0:
                return Response(status=status.HTTP_400_BAD_REQUEST)
            return Response(status=status.HTTP_204_NO_CONTENT)

        _, created = Favorite.objects.get_or_create(
            user=current_user, recipe=recipe
        )
        if not created:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        serializer_recipe = RecipeShortSerializer(
            recipe, context={'request': request})
        return Response(
            data=serializer_recipe.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post', 'delete'], url_path='shopping_cart')
    def manage_shopping_cart(self, request, pk=None):
        recipe = get_object_or_404(Recipe, pk=pk)
        current_user = request.user

        if request.method == 'DELETE':
            deleted, _ = ShoppingCart.objects.filter(
                user=current_user, recipe=recipe
            ).delete()
            if deleted == 0:
                return Response(status=status.HTTP_400_BAD_REQUEST)
            return Response(status=status.HTTP_204_NO_CONTENT)

        _, created = ShoppingCart.objects.get_or_create(
            user=current_user, recipe=recipe
        )
        if not created:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        serializer_recipe = RecipeShortSerializer(
            recipe, context={'request': request})
        return Response(
            data=serializer_recipe.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], url_path='download_shopping_cart')
    def download_shopping_cart(self, request):
        current_user = request.user
        ingredients = (
            RecipeIngredient.objects
            .filter(recipe__in_shopping_cart_of__user=current_user)
            .values('ingredients__name', 'ingredients__measurement_unit')
            .annotate(total_amount=Sum('amount'))
            .order_by('ingredients__name')
        )

        csv_string = export_ingredients_to_csv(ingredients)

        response = HttpResponse(
            '\ufeff' + csv_string,
            content_type='text/csv; charset=utf-8'
        )
        response['Content-Disposition'] = (
            'attachment; filename="shopping_cart.csv"'
        )
        return response


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class IngredientsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    filter_backends = [SearchFilter, ]
    search_fields = ['name', ]
