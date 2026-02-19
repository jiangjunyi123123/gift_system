from rest_framework import serializers
from .models import Supplier, ShipmentPhoto


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'contact', 'phone', 'address', 'note', 'is_active', 'created_at', 'updated_at']


class ShipmentPhotoSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ShipmentPhoto
        fields = ['id', 'purchase_order', 'image', 'image_url', 'note', 'created_by', 'created_at']
        read_only_fields = ['created_by', 'created_at']

    def get_image_url(self, obj):
        if obj.image:
            try:
                return obj.image.url
            except Exception:
                pass
        return None
