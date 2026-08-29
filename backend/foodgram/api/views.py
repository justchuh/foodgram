from django.db.models import Prefetch
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from recipe.models import Favorite, Recipe, ShoppingCart, Tag
from api.serializers import RecipeSerializer, TagSerializer
from django.urls import reverse
from django.shortcuts import get_object_or_404
from django.views.generic import RedirectView
from djoser.views import UserViewSet as DjoserViewSet
from .serializers import UserAvatarSerializer


class UserViewSet(DjoserViewSet):
    @action(detail=False, methods=['put', 'delete'], url_path='me/avatar',
            permission_classes=[IsAuthenticated, ])
    def avatar(self, request):
        user = self.request.user
        if request.method == "DELETE":
            user.avatar.delete(save=True)  # удаляет файл и обновляет БД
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
            'short-link': request.build_absolute_uri(short_url),
        })


class TagViewSet(generics.ListAPIView, generics.RetrieveAPIView):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
