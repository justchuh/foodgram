from django.urls import include, path, re_path
from rest_framework.routers import DefaultRouter
from djoser.views import UserViewSet as DjoserViewSet
from .views import RecipeViewSet, RecipeShortRedirectView, TagViewSet

router = DefaultRouter()
router.register("users", DjoserViewSet, basename="users")
router.register("recipes", RecipeViewSet, basename="recipes")
router.register("tags", TagViewSet, basename="tags")

urlpatterns = [
    path("auth/", include("djoser.urls.authtoken")),
    re_path(r"^s/(?P<short_code>[0-9a-f]{8})/$",
            RecipeShortRedirectView.as_view(), name="recipe_short_redirect"),
    path("", include(router.urls)),
]
