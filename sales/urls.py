from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CustomerViewSet,
    CustomerVisitViewSet,
    SalesOrderViewSet,
    SalesSessionViewSet,
    ProductRecommendationViewSet,
    ProductSearchView
)

router = DefaultRouter()
router.register(r'customers', CustomerViewSet)
router.register(r'customer-visits', CustomerVisitViewSet)
router.register(r'orders', SalesOrderViewSet)
router.register(r'sessions', SalesSessionViewSet)
router.register(r'recommendations', ProductRecommendationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('products/search/', ProductSearchView.as_view(), name='product-search'),
]