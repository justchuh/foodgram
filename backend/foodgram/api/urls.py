from django.urls import include, path
from rest_framework.routers import DefaultRouter

from djoser.views import UserViewSet
from .views import RecipeViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="users")
router.registre("recipes", RecipeViewSet, basename="recipes")

urlpatterns = [
    path("auth/", include("djoser.urls.authtoken")),
    path("", include(router.urls)),
]
