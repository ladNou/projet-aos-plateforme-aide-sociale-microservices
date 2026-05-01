from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuthViewSet, CompteViewSet

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', CompteViewSet, basename='users')

urlpatterns = [
    path('', include(router.urls)),
]