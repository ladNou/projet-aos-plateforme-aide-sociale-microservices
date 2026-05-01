from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AideViewSet, DonViewSet

router = DefaultRouter()
router.register(r'aides', AideViewSet)
router.register(r'dons', DonViewSet)

urlpatterns = [
    path('', include(router.urls)),
]