from django.shortcuts import render
from rest_framework.viewsets import ViewSet
from recipe.models import Recipe
from .serializers import RecipeSerializer
# Create your views here.


class RecipeViewSet(ViewSet):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer
