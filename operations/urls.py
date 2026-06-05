from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'operations', views.InventoryTransactionViewSet, basename='operation')

urlpatterns = [
    path('', include(router.urls)),
]