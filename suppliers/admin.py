from django.contrib import admin
from .models import Supplier, ShipmentPhoto


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact', 'phone', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'contact', 'phone']


@admin.register(ShipmentPhoto)
class ShipmentPhotoAdmin(admin.ModelAdmin):
    list_display = ['id', 'purchase_order', 'created_by', 'created_at']
