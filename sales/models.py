from django.db import models
from django.conf import settings
from products.models import Product


class Customer(models.Model):
    CUSTOMER_TYPES = [
        ('retail', '散客'),
        ('vip', 'VIP客户'),
        ('enterprise', '企业客户'),
    ]

    SHIPPING_METHODS = [
        ('pickup', '到店自提'),
        ('delivery', '货拉拉配送上门'),
        ('custom', '其它方式'),
    ]

    nickname = models.CharField(max_length=100, verbose_name="客户昵称")
    phone = models.CharField(max_length=20, verbose_name="联系电话")
    address = models.TextField(blank=True, verbose_name="客户地址")
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPES, default='retail', verbose_name="客户类型")
    shipping_method = models.CharField(max_length=20, choices=SHIPPING_METHODS, default='pickup',
                                       verbose_name="发货方式")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "客户"
        verbose_name_plural = "客户"
        db_table = 'sales_customer'

    def __str__(self):
        return f"{self.nickname} ({self.phone})"


class CustomerVisit(models.Model):
    VISIT_TYPES = [
        ('visit', 'visit'),
        ('followup', 'followup'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='visits')
    visit_type = models.CharField(max_length=20, choices=VISIT_TYPES, default='visit')
    visit_date = models.DateField(null=True, blank=True)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Customer Visit"
        verbose_name_plural = "Customer Visits"
        db_table = 'sales_customervisit'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.customer.nickname} {self.visit_type}'


class SalesOrder(models.Model):
    ORDER_STATUS = [
        ('draft', '草稿'),
        ('confirmed', '已确认'),
        ('paid', '已支付'),
        ('delivered', '已发货'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    ]

    order_number = models.CharField(max_length=50, unique=True, verbose_name="订单号")
    # 修改：customer 字段改为可选
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="客户")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="订单总额")
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="已收金额")
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='draft', verbose_name="订单状态")
    notes = models.TextField(blank=True, verbose_name="备注")
    # 新增字段：合同和客户信息
    contract_image = models.ImageField(upload_to='contracts/', blank=True, null=True, verbose_name="合同照片")
    contract_images = models.JSONField(default=list, blank=True, verbose_name="合同/产品组合图片", help_text="多张图片路径列表")
    wedding_date = models.DateField(null=True, blank=True, verbose_name="婚礼日期")
    delivery_date = models.DateField(null=True, blank=True, verbose_name="发货时间")
    wedding_location = models.CharField(max_length=255, blank=True, verbose_name="婚礼地点")
    package_combination = models.JSONField(default=list, blank=True, verbose_name="套餐组合", help_text="存储套餐组合信息")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="创建人")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "销售订单"
        verbose_name_plural = "销售订单"
        db_table = 'sales_salesorder'
        ordering = ['-created_at']

    def __str__(self):
        return self.order_number

    def save(self, *args, **kwargs):
        if not self.order_number:
            import datetime
            import random
            timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
            random_str = str(random.randint(1000, 9999))
            self.order_number = f"SO{timestamp}{random_str}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='items', verbose_name="订单")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="商品")
    specification = models.CharField(max_length=100, blank=True, verbose_name="规格")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="单价")
    quantity = models.PositiveIntegerField(default=1, verbose_name="数量")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="小计")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "订单商品"
        verbose_name_plural = "订单商品"
        db_table = 'sales_orderitem'

    def save(self, *args, **kwargs):
        self.subtotal = self.unit_price * self.quantity
        super().save(*args, **kwargs)


class SalesSession(models.Model):
    """销售会话，用于临时保存购物车数据"""
    session_id = models.CharField(max_length=100, unique=True, verbose_name="会话ID")
    customer_data = models.JSONField(default=dict, blank=True, verbose_name="客户数据")
    cart_items = models.JSONField(default=list, blank=True, verbose_name="购物车商品")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="总额")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="创建人")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "销售会话"
        verbose_name_plural = "销售会话"
        db_table = 'sales_salessession'
        ordering = ['-created_at']

    def __str__(self):
        return f"Session {self.session_id}"


class ProductRecommendation(models.Model):
    """商品推荐规则"""
    name = models.CharField(max_length=100, verbose_name="规则名称")
    condition = models.JSONField(verbose_name="条件")
    recommended_products = models.ManyToManyField(Product, verbose_name="推荐商品")
    is_active = models.BooleanField(default=True, verbose_name="是否激活")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "商品推荐"
        verbose_name_plural = "商品推荐"
        db_table = 'sales_productrecommendation'

    def __str__(self):
        return self.name