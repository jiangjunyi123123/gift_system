from rest_framework import serializers
from .models import Customer, SalesOrder, OrderItem, SalesSession, ProductRecommendation, CustomerVisit
from products.models import Product
import uuid
import json
from django.contrib.auth.models import User
from decimal import Decimal  # 添加 Decimal 导入


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_full_path = serializers.CharField(source='category.get_full_path', read_only=True)
    image_url = serializers.SerializerMethodField()
    stock_status = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'product_code', 'name', 'specification', 'unit', 'brand',
            'price', 'stock_quantity', 'category_name', 'category_full_path',
            'image', 'image_url', 'is_active', 'stock_status'
        ]

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            if request and hasattr(obj.image, 'url'):
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None

    def get_stock_status(self, obj):
        if obj.stock_quantity == 0:
            return 'out_of_stock'
        elif obj.stock_quantity < 10:
            return 'low_stock'
        else:
            return 'in_stock'


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'


class CustomerVisitSerializer(serializers.ModelSerializer):
    customer_info = CustomerSerializer(source='customer', read_only=True)
    customer_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    customer_phone = serializers.CharField(write_only=True, required=False, allow_blank=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = CustomerVisit
        fields = '__all__'
        read_only_fields = ('created_by', 'created_at')

    def create(self, validated_data):
        customer_name = validated_data.pop('customer_name', '').strip()
        customer_phone = validated_data.pop('customer_phone', '').strip()

        if 'customer' not in validated_data:
            if not customer_phone:
                raise serializers.ValidationError({'customer_phone': 'required'})
            customer, _ = Customer.objects.get_or_create(
                phone=customer_phone,
                defaults={
                    'nickname': customer_name or customer_phone,
                    'customer_type': 'retail',
                    'shipping_method': 'pickup',
                    'address': ''
                }
            )
            validated_data['customer'] = customer

        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user

        return super().create(validated_data)


class OrderItemSerializer(serializers.ModelSerializer):
    product_info = ProductSerializer(source='product', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_image = serializers.ImageField(source='product.image', read_only=True)
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    stock_quantity = serializers.IntegerField(source='product.stock_quantity', read_only=True)
    specification_display = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = '__all__'

    def get_specification_display(self, obj):
        if obj.specification:
            return obj.specification
        elif obj.product and obj.product.specification:
            return obj.product.specification
        return ""


class SalesOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    customer_info = CustomerSerializer(source='customer', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    customer_visits = serializers.SerializerMethodField()

    total_quantity = serializers.SerializerMethodField()
    customer_data = serializers.JSONField(write_only=True, required=False)
    cart_items = serializers.JSONField(write_only=True, required=False)
    final_quote = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)

    # 修复：添加前端兼容字段
    items_data = serializers.JSONField(write_only=True, required=False)  # 兼容前端的 items 字段
    # 订单详情修改数量：PATCH 时传 items_update = [{ "id": 订单明细id, "quantity": 数量 }, ...]
    items_update = serializers.JSONField(write_only=True, required=False)

    class Meta:
        model = SalesOrder
        fields = '__all__'
        read_only_fields = ('order_number', 'created_by')  # 这些字段自动生成

    def get_total_quantity(self, obj):
        return sum(item.quantity for item in obj.items.all())

    def get_customer_visits(self, obj):
        try:
            if not obj.customer_id:
                return []
            visits = CustomerVisit.objects.filter(customer_id=obj.customer_id).select_related(
                'customer', 'created_by'
            ).order_by('-created_at')
            return CustomerVisitSerializer(visits, many=True, context=self.context).data
        except Exception:
            return []

    def create(self, validated_data):
        customer_data = validated_data.pop('customer_data', {})
        cart_items = validated_data.pop('cart_items', [])
        final_quote = validated_data.pop('final_quote', None)

        # 修复：兼容前端发送的 items 字段
        if not cart_items:
            cart_items = validated_data.pop('items_data', [])

        # 修复：移除前端可能发送的不必要字段
        validated_data.pop('total_amount', None)
        validated_data.pop('status', None)
        # contract_images 由 view 预处理后传入（JSON 字符串或列表）
        if isinstance(validated_data.get('contract_images'), str):
            try:
                validated_data['contract_images'] = json.loads(validated_data['contract_images'])
            except (json.JSONDecodeError, TypeError):
                validated_data['contract_images'] = []

        # 修复：自动生成订单号
        if 'order_number' not in validated_data:
            validated_data['order_number'] = f"SO{uuid.uuid4().hex[:8].upper()}"

        # 修复：自动设置创建用户
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user
        else:
            # 如果没有登录用户，使用默认用户或第一个用户
            try:
                default_user = User.objects.first()
                if default_user:
                    validated_data['created_by'] = default_user
            except:
                pass

        # 修复：确保客户数据完整 - 这是关键！
        customer = None

        # 验证客户数据完整性
        if not customer_data.get('nickname') or not customer_data.get('phone'):
            # 如果客户数据不完整，使用默认值
            customer_data['nickname'] = customer_data.get('nickname') or '匿名客户'
            customer_data['phone'] = customer_data.get('phone') or f"temp_{uuid.uuid4().hex[:8]}"
            customer_data['customer_type'] = customer_data.get('customer_type', 'retail')
            customer_data['shipping_method'] = customer_data.get('shipping_method', 'pickup')
            customer_data['address'] = customer_data.get('address', '')

        # 尝试创建客户
        try:
            customer_serializer = CustomerSerializer(data=customer_data)
            if customer_serializer.is_valid():
                customer = customer_serializer.save()
            else:
                # 如果序列化器验证失败，直接创建客户对象
                print(f"客户序列化器错误: {customer_serializer.errors}")
                customer = Customer.objects.create(
                    nickname=customer_data['nickname'],
                    phone=customer_data['phone'],
                    customer_type=customer_data['customer_type'],
                    shipping_method=customer_data['shipping_method'],
                    address=customer_data['address']
                )
        except Exception as e:
            print(f"客户创建异常: {e}")
            # 最后的备选方案
            try:
                customer = Customer.objects.create(
                    nickname='系统客户',
                    phone=f'sys_{uuid.uuid4().hex[:6]}',
                    customer_type='retail',
                    shipping_method='pickup'
                )
            except Exception as final_error:
                print(f"最终客户创建失败: {final_error}")
                raise serializers.ValidationError({
                    'customer': f'无法创建客户: {str(final_error)}'
                })

        validated_data['customer'] = customer

        # 创建订单
        order = super().create(validated_data)

        # 修复：确保 total_amount 是 Decimal 类型
        total_amount = Decimal('0')
        order_items_created = []

        for item_data in cart_items:
            product_id = item_data.get('product_id')
            specification = item_data.get('specification', '')
            quantity = item_data.get('quantity', 1)
            unit_price = item_data.get('unit_price', 0)

            try:
                product = Product.objects.get(id=product_id)
                if not unit_price:
                    unit_price = product.price

                # 修复：确保价格和数量是正确类型
                unit_price_decimal = Decimal(str(unit_price))
                quantity_int = int(quantity)

                order_item = OrderItem.objects.create(
                    order=order,
                    product=product,
                    specification=specification,
                    unit_price=unit_price_decimal,
                    quantity=quantity_int
                )
                # 修复：确保 subtotal 是 Decimal 类型
                total_amount += Decimal(str(order_item.subtotal))
                order_items_created.append(order_item)

                # 修复：库存检查逻辑优化
                if product.stock_quantity >= quantity_int:
                    product.stock_quantity -= quantity_int
                    product.save()
                else:
                    # 记录库存不足，但不阻止订单创建（支持预售）
                    print(f"库存不足警告: 商品 {product.name} 库存 {product.stock_quantity}, 需求 {quantity_int}")

            except Product.DoesNotExist:
                # 修复：商品不存在时继续处理其他商品
                print(f"商品不存在: ID {product_id}")
                continue

        # 若前端传入最终报价（议价/抹零后），则使用最终报价作为订单金额
        if final_quote is not None and final_quote >= 0:
            order.total_amount = Decimal(str(final_quote))
        else:
            order.total_amount = total_amount
        order.save()

        return order

    def update(self, instance, validated_data):
        items_update = validated_data.pop('items_update', None) or []
        super().update(instance, validated_data)
        if items_update:
            for entry in items_update:
                oi_id = entry.get('id')
                try:
                    qty = int(entry.get('quantity', 0))
                except (TypeError, ValueError):
                    continue
                if oi_id is None or qty < 0:
                    continue
                try:
                    item = OrderItem.objects.get(id=oi_id, order=instance)
                    item.quantity = max(1, qty)
                    item.save()
                except OrderItem.DoesNotExist:
                    continue
            total_amount = sum(item.subtotal for item in instance.items.all())
            instance.total_amount = total_amount
            instance.save(update_fields=['total_amount'])
        return instance


class SalesSessionSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    cart_items_display = serializers.SerializerMethodField()

    class Meta:
        model = SalesSession
        fields = '__all__'

    def get_cart_items_display(self, obj):
        display_items = []
        for item in obj.cart_items:
            try:
                product = Product.objects.get(id=item.get('product_id'))
                display_items.append({
                    'product_id': product.id,
                    'product_name': product.name,
                    'product_code': product.product_code,
                    'specification': item.get('specification', ''),
                    'quantity': item.get('quantity', 1),
                    'unit_price': item.get('unit_price', product.price),
                    'image_url': product.image.url if product.image else None
                })
            except Product.DoesNotExist:
                continue
        return display_items


class ProductRecommendationSerializer(serializers.ModelSerializer):
    recommended_products_info = ProductSerializer(source='recommended_products', many=True, read_only=True)

    class Meta:
        model = ProductRecommendation
        fields = '__all__'


class ProductSearchSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    category_full_path = serializers.CharField(source='category.get_full_path', read_only=True)
    stock_status = serializers.SerializerMethodField()
    specification_display = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'product_code', 'name', 'specification', 'unit', 'brand',
            'price', 'stock_quantity', 'category', 'category_full_path',
            'image', 'image_url', 'is_active', 'stock_status', 'specification_display'
        ]

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            if request and hasattr(obj.image, 'url'):
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None

    def get_stock_status(self, obj):
        if obj.stock_quantity == 0:
            return 'out_of_stock'
        elif obj.stock_quantity < 10:
            return 'low_stock'
        else:
            return 'in_stock'

    def get_specification_display(self, obj):
        if obj.specification:
            return obj.specification
        return ""