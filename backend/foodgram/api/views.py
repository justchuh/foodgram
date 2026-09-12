from api.serializers import (AuthorSerializer, IngredientSerializer,
                             RecipeCreateSerializer, RecipeSerializer,
                             SubscriptionCreateSerializer, TagSerializer)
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
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .csv_export import export_ingredients_to_csv
from .filters import IngredientSearchFilter, RecipeFilter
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

    def _parse_recipes_limit(self, request):
        raw = request.query_params.get('recipes_limit')
        try:
            return int(raw) if raw else None
        except (TypeError, ValueError):
            return None

    @action(detail=False, methods=['put', 'delete'], url_path='me/avatar',
            permission_classes=[IsAuthenticated, ])
    def avatar(self, request):
        user = self.request.user
        if request.method == "DELETE":
            user.avatar.delete(save=True)
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = UserAvatarSerializer(
            user, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get', ],
            url_path='subscriptions',
            permission_classes=[IsAuthenticated, ])
    def get_user_subscriptions(self, request):
        current_user = request.user
        authors = User.objects.filter(
            subscribers__user=current_user).order_by('id').distinct()

        recipes_limit = self._parse_recipes_limit(request)
        page = self.paginate_queryset(authors)
        serializer_subscribers = AuthorSerializer(
            page,
            many=True,
            context={
                'request': request,
                'recipes_limit': recipes_limit,
            },
        )
        return self.get_paginated_response(serializer_subscribers.data)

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

        # Валидация подписки (нельзя подписаться на самого себя)
        # вынесена в сериализатор.
        serializer = SubscriptionCreateSerializer(
            data={'author': author.pk},
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True)

        _, created = Subscription.objects.get_or_create(
            user=current_user,
            author=serializer.validated_data['author'],
        )
        if not created:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        recipes_limit = self._parse_recipes_limit(request)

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
    permission_classes = [IsAuthorOrReadOnly, ]

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return RecipeCreateSerializer
        return RecipeSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = (
            Recipe.objects
            .select_related("author")
            .prefetch_related(
                "tags",
                "recipe_ingredients__ingredients",
            )
        )

        if user.is_authenticated:
            fav_qs = Favorite.objects.filter(user=user)
            cart_qs = ShoppingCart.objects.filter(user=user)
        else:
            fav_qs = Favorite.objects.none()
            cart_qs = ShoppingCart.objects.none()

        return queryset.prefetch_related(
            Prefetch("favorited_by", queryset=fav_qs),
            Prefetch("in_shopping_cart_of", queryset=cart_qs),
        )

    @action(detail=True, methods=["get", ], url_path='get-link')
    def get_link(self, request, pk=None):
        recipe = get_object_or_404(Recipe, pk=pk)
        short_url = reverse('recipe_short_redirect', kwargs={
                            'short_code': recipe.short_code})
        return Response({
            'short-link': request.build_absolute_uri(short_url),
        })

    def _toggle_relation(self, request, pk, model):
        recipe = get_object_or_404(Recipe, pk=pk)
        current_user = request.user

        if request.method == 'DELETE':
            deleted, _ = model.objects.filter(
                user=current_user, recipes=recipe,
            ).delete()
            if deleted == 0:
                return Response(status=status.HTTP_400_BAD_REQUEST)
            return Response(status=status.HTTP_204_NO_CONTENT)

        _, created = model.objects.get_or_create(
            user=current_user, recipes=recipe,
        )
        if not created:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        serializer = RecipeShortSerializer(
            recipe, context={'request': request},
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True, methods=['post', 'delete'],
        url_path='favorite',
        permission_classes=[IsAuthenticated],
    )
    def manage_favorite(self, request, pk=None):
        return self._toggle_relation(request, pk, Favorite)

    @action(
        detail=True, methods=['post', 'delete'],
        url_path='shopping_cart',
        permission_classes=[IsAuthenticated],
    )
    def manage_shopping_cart(self, request, pk=None):
        return self._toggle_relation(request, pk, ShoppingCart)

    @action(detail=False, methods=['get'],
            url_path='download_shopping_cart',
            permission_classes=[IsAuthenticated, ])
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
    filter_backends = [IngredientSearchFilter]
    search_fields = ["^name"]
