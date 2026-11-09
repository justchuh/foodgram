from django.urls import include, path, re_path
from rest_framework.routers import DefaultRouter

from .views import (IngredientsViewSet, RecipeShortRedirectView, RecipeViewSet,
                    TagViewSet, UserViewSet)

router = DefaultRouter()
router.register("users", UserViewSet, basename="users")
router.register("recipes", RecipeViewSet, basename="recipes")
router.register("tags", TagViewSet, basename="tags")
router.register("ingredients", IngredientsViewSet, basename="ingredients")

urlpatterns = [
    path("auth/", include("djoser.urls.authtoken")),
    re_path(r"^s/(?P<short_code>[0-9a-f]{8})/$",
            RecipeShortRedirectView.as_view(), name="recipe_short_redirect"),
    path("", include(router.urls)),
    # path("", , name"about"),
    # path("about/", , name"about"),
]
