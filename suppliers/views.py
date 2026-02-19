from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Supplier, ShipmentPhoto
from .serializers import SupplierSerializer, ShipmentPhotoSerializer
from inventory.models import PurchaseOrder


class SupplierViewSet(viewsets.ModelViewSet):
    """供应商管理"""
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        if self.request.query_params.get('active') == '1':
            qs = qs.filter(is_active=True)
        return qs.order_by('name')


class ShipmentPhotoViewSet(viewsets.ModelViewSet):
    """发货照片管理"""
    queryset = ShipmentPhoto.objects.select_related('purchase_order', 'created_by').all()
    serializer_class = ShipmentPhotoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        po_id = self.request.query_params.get('purchase_order', '').strip()
        if po_id:
            qs = qs.filter(purchase_order_id=po_id)
        return qs.order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
