from api.serializers import (AuthorSerializer, IngredientSerializer,
                             RecipeCreateSerializer, RecipeSerializer,
                             TagSerializer)
from django.contrib.auth import get_user_model
from django.db.models import Prefetch, Sum
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import RedirectView
from django_filters.rest_framework import DjangoFilterBackend
from djoser.views import UserViewSet as DjoserViewSet
from recipe.models import (Favorite, Ingredient, Recipe, RecipeIngredient,
                           ShoppingCart, Subscription, Tag)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .csv_export import export_ingredients_to_csv
from .filters import RecipeFilter
from .paginations import LimitPageNumberPaginations
from .permissions import IsAuthorOrReadOnly
from .serializers import RecipeShortSerializer, UserAvatarSerializer

User = get_user_model()


class UserViewSet(DjoserViewSet):
    pagination_class = LimitPageNumberPaginations

    def get_permissions(self):
        permissions = super().get_permissions()
        if self.action == "me":
            return [IsAuthenticated()]
        return permissions

    @action(detail=False, methods=['put', 'delete'], url_path='me/avatar',
            permission_classes=[IsAuthenticated, ])
    def avatar(self, request):
        user = self.request.user
        if request.method == "DELETE":
            user.avatar.delete(save=True)
            return Response(status=status.HTTP_204_NO_CONTENT)

        if "avatar" not in request.data:
            return Response(
                {"avatar": "Обязательное поле."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = UserAvatarSerializer(
            user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            UserAvatarSerializer(
                user, context={'request': request}).data,
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get', ],
            url_path='subscriptions',
            permission_classes=[IsAuthenticated, ])
    def get_user_subscriptions(self, request):
        current_user = request.user
        authors = User.objects.filter(
            subscribers__user=current_user).order_by('id').distinct()

        recipes_limit = request.query_params.get('recipes_limit')
        try:
            recipes_limit = int(recipes_limit) if recipes_limit else None
        except (TypeError, ValueError):
            recipes_limit = None

        paginator = LimitPageNumberPaginations()
        page = paginator.paginate_queryset(authors, request)

        serializer_subscribers = AuthorSerializer(
            page,
            many=True,
            context={
                'request': request,
                'recipes_limit': recipes_limit,
            })
        return paginator.get_paginated_response(
            serializer_subscribers.data)

    @action(detail=True, methods=['post', 'delete'],
            url_path='subscribe',
            permission_classes=[IsAuthenticated, ])
    def manage_subscribe(self, request, id=None):
        author = get_object_or_404(User, pk=id)
        current_user = request.user

        if request.method == 'DELETE':
            deleted, _ = Subscription.objects.filter(
                user=current_user, author=author
            ).delete()
            if deleted == 0:
                return Response(status=status.HTTP_400_BAD_REQUEST)
            return Response(status=status.HTTP_204_NO_CONTENT)
        if current_user == author:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        _, created = Subscription.objects.get_or_create(
            user=current_user, author=author
        )
        if not created:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        recipes_limit = request.query_params.get('recipes_limit')
        try:
            recipes_limit = int(recipes_limit) if recipes_limit else None
        except (TypeError, ValueError):
            recipes_limit = None

        serializer_subscribe = AuthorSerializer(
            author,
            context={
                'request': request,
                'recipes_limit': recipes_limit,
            })
        return Response(
            data=serializer_subscribe.data, status=status.HTTP_201_CREATED)


class RecipeShortRedirectView(RedirectView):
    permanent = False

    def get_redirect_url(self, short_code, *args, **kwargs):
        recipe = get_object_or_404(Recipe, short_code=short_code)
        return f"/recipes/{recipe.pk}/"


class RecipeViewSet(viewsets.ModelViewSet):
    pagination_class = LimitPageNumberPaginations
    serializer_class = RecipeSerializer
    http_method_names = ['get', 'post', 'patch', 'delete']
    filter_backends = [DjangoFilterBackend, ]
    filterset_class = RecipeFilter

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return RecipeCreateSerializer
        return RecipeSerializer

    def get_permissions(self):
        if self.action in ('manage_favorite', 'manage_shopping_cart',
                           'download_shopping_cart'):
            return [IsAuthenticated(), ]
        return [IsAuthorOrReadOnly(), ]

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
            'short-link': request.build_absolute_uri(short_url),
        })

    @action(detail=True, methods=['post', 'delete'],
            url_path='favorite')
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

    @action(detail=True, methods=['post', 'delete'],
            url_path='shopping_cart')
    def manage_shopping_cart(self, request, pk=None):
        recipe = get_object_or_404(Recipe, pk=pk)
        current_user = request.user

        if request.method == 'DELETE':
            deleted, _ = ShoppingCart.objects.filter(
                user=current_user, recipes=recipe
            ).delete()
            if deleted == 0:
                return Response(status=status.HTTP_400_BAD_REQUEST)
            return Response(status=status.HTTP_204_NO_CONTENT)

        _, created = ShoppingCart.objects.get_or_create(
            user=current_user, recipes=recipe
        )
        if not created:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        serializer_recipe = RecipeShortSerializer(
            recipe, context={'request': request})
        return Response(
            data=serializer_recipe.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'],
            url_path='download_shopping_cart')
    def download_shopping_cart(self, request):
        current_user = request.user
        ingredients = (
            RecipeIngredient.objects
            .filter(recipe__in_shopping_cart_of__user=current_user)
            .values('ingredients__name', 'ingredients__measurement_unit')
            .annotate(total_amount=Sum('amount'))
            .order_by('ingredients__name')
        )

        return export_ingredients_to_csv(ingredients)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class IngredientsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    # Поиск по ?search= работает только с подключённым SearchFilter.
    filter_backends = [SearchFilter]
    search_fields = ['^name', ]

    def get_queryset(self):
        queryset = super().get_queryset()
        name = self.request.query_params.get('name', '')
        if name:
            return queryset.filter(name__istartswith=name)
        return queryset
