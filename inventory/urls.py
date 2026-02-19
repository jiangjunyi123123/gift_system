from django.urls import path, include
from rest_framework.routers import DefaultRouter
from inventory.views import (
    StockMoveViewSet, StockLockViewSet, PurchaseOrderViewSet, PurchaseItemViewSet,
    ProductionOrderViewSet, SpotSalesViewSet
)

router = DefaultRouter()
router.register(r'stock-moves', StockMoveViewSet)
router.register(r'stock-locks', StockLockViewSet)
router.register(r'purchase-items', PurchaseItemViewSet)
router.register(r'purchase-orders', PurchaseOrderViewSet)
router.register(r'production-orders', ProductionOrderViewSet)
router.register(r'spot-sales', SpotSalesViewSet, basename='spot-sales')

urlpatterns = [
    path('', include(router.urls)),
]
