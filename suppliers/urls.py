from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SupplierViewSet, ShipmentPhotoViewSet

router = DefaultRouter()
router.register(r'suppliers', SupplierViewSet, basename='supplier')
router.register(r'shipment-photos', ShipmentPhotoViewSet, basename='shipment-photo')

urlpatterns = [
    path('', include(router.urls)),
]
