import re
from rest_framework import serializers
from inventory.models import StockMove, StockLock, PurchaseOrder, PurchaseItem, ProductionOrder


class StockMoveSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    product_image = serializers.ImageField(source='product.image', read_only=True)
    product_images = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    purchase_order_ref = serializers.SerializerMethodField()
    purchase_item_display = serializers.SerializerMethodField()

    class Meta:
        model = StockMove
        fields = [
            'id',
            'product',
            'product_name',
            'product_code',
            'product_image',
            'product_images',
            'move_type',
            'quantity',
            'location',
            'note',
            'before_stock',
            'after_stock',
            'created_by',
            'created_by_name',
            'created_at',
            'purchase_item',
            'purchase_order_ref',
            'purchase_item_display',
        ]
        read_only_fields = ['before_stock', 'after_stock', 'created_by', 'created_at']

    def get_purchase_order_ref(self, obj):
        if obj.purchase_item and obj.purchase_item.purchase_order_id:
            return getattr(obj.purchase_item.purchase_order, 'purchase_number', '')
        return None

    def get_purchase_item_display(self, obj):
        if not obj.purchase_item:
            return None
        it = obj.purchase_item
        return f"{it.product_name} {it.specification or ''} 需{it.required_qty} 已到{it.received_qty}"

    def get_product_images(self, obj):
        urls = []
        if obj.product.image:
            try:
                urls.append(obj.product.image.url)
            except Exception:
                pass
        text = f'{obj.product.description or ""}\n{obj.product.notes or ""}'
        for match in re.findall(r'https?://\S+', text):
            cleaned = match.strip().rstrip(')')
            if cleaned and cleaned not in urls:
                urls.append(cleaned)
        return urls

    def validate(self, attrs):
        move_type = attrs.get('move_type')
        quantity = attrs.get('quantity')
        product = attrs.get('product')
        purchase_item = attrs.get('purchase_item')

        if quantity is None or quantity <= 0:
            raise serializers.ValidationError('Quantity must be greater than 0')

        if move_type not in ('inbound', 'outbound'):
            raise serializers.ValidationError('Invalid move_type')

        if move_type == 'outbound' and purchase_item:
            raise serializers.ValidationError('出库不能关联采购项')

        if purchase_item and product and purchase_item.product_id != product.id:
            raise serializers.ValidationError('采购项与入库商品不一致')

        if product and move_type == 'outbound' and product.stock_quantity < quantity:
            raise serializers.ValidationError('Insufficient stock')

        return attrs


class StockLockSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    order_notes = serializers.CharField(source='order.notes', read_only=True)
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    product_image = serializers.SerializerMethodField()
    current_stock = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = StockLock
        fields = [
            'id', 'order', 'order_number', 'order_notes',
            'product', 'product_name', 'product_code', 'product_image',
            'specification', 'required_qty', 'locked_qty', 'shortage_qty',
            'current_stock', 'status',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['locked_qty', 'shortage_qty', 'created_by', 'created_at', 'updated_at']

    def get_product_image(self, obj):
        if obj.product and obj.product.image:
            try:
                return obj.product.image.url
            except Exception:
                pass
        return None

    def get_current_stock(self, obj):
        if obj.product:
            return obj.product.stock_quantity
        return 0


class PurchaseItemSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    product_image = serializers.SerializerMethodField()

    class Meta:
        model = PurchaseItem
        fields = [
            'id', 'product', 'product_name', 'product_code', 'product_image',
            'specification', 'required_qty', 'received_qty', 'unit_price', 'note',
            'tracking_number', 'express_company'
        ]

    def get_product_image(self, obj):
        if obj.product and obj.product.image:
            try:
                return obj.product.image.url
            except Exception:
                pass
        return None


class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseItemSerializer(many=True, read_only=True)
    order_number_ref = serializers.CharField(source='order.order_number', read_only=True)
    order_customer_name = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'purchase_number', 'order', 'order_number_ref', 'order_customer_name',
            'order_note', 'status', 'status_display', 'tracking_number', 'express_company',
            'total_amount', 'note', 'shipment_photo_urls',
            'items', 'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['purchase_number', 'created_by', 'created_at', 'updated_at']

    shipment_photo_urls = serializers.SerializerMethodField()

    def get_order_customer_name(self, obj):
        if obj.order and obj.order.customer:
            return obj.order.customer.nickname or ''
        return ''

    def get_shipment_photo_urls(self, obj):
        urls = []
        try:
            for p in obj.shipment_photos.all():
                if p.image:
                    urls.append(p.image.url)
        except Exception:
            pass
        return urls


class ProductionOrderSerializer(serializers.ModelSerializer):
    purchase_number = serializers.CharField(source='purchase_order.purchase_number', read_only=True)
    order_number_ref = serializers.SerializerMethodField()
    order_customer_name = serializers.SerializerMethodField()
    purchase_order_id = serializers.IntegerField(source='purchase_order.id', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    items = serializers.SerializerMethodField()

    class Meta:
        model = ProductionOrder
        fields = [
            'id', 'purchase_order_id', 'purchase_number', 'order_number_ref', 'order_customer_name',
            'status', 'status_display', 'note', 'damage_note', 'damage_qty', 'empty_note', 'empty_qty',
            'completed_at', 'created_at', 'updated_at', 'items'
        ]
        read_only_fields = ['completed_at', 'created_at', 'updated_at']

    def get_order_number_ref(self, obj):
        if obj.purchase_order and obj.purchase_order.order:
            return obj.purchase_order.order.order_number
        return ''

    def get_order_customer_name(self, obj):
        if obj.purchase_order and obj.purchase_order.order and obj.purchase_order.order.customer:
            return obj.purchase_order.order.customer.nickname or ''
        return ''

    def get_items(self, obj):
        if not obj.purchase_order_id:
            return []
        from inventory.serializers import PurchaseItemSerializer
        return PurchaseItemSerializer(obj.purchase_order.items.all(), many=True).data
