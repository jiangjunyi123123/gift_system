from django.db import models
from django.conf import settings


class StockMove(models.Model):
    """库存出入库记录。入库时可关联采购项，自动回写 PurchaseItem.received_qty"""
    MOVE_TYPES = [
        ('inbound', 'Inbound'),
        ('outbound', 'Outbound'),
    ]

    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='stock_moves')
    move_type = models.CharField(max_length=20, choices=MOVE_TYPES)
    quantity = models.PositiveIntegerField()
    location = models.CharField(max_length=100, blank=True)
    note = models.CharField(max_length=255, blank=True)
    before_stock = models.IntegerField(default=0)
    after_stock = models.IntegerField(default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    purchase_item = models.ForeignKey(
        'PurchaseItem', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='stock_moves', verbose_name='关联采购项'
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.product.name} {self.move_type} {self.quantity}"


class StockLock(models.Model):
    """库存订单锁定 - 根据订单需求锁定库存"""
    LOCK_STATUS = [
        ('locked', '已锁定'),
        ('released', '已释放'),
        ('fulfilled', '已出库'),
    ]

    order = models.ForeignKey('sales.SalesOrder', on_delete=models.CASCADE, related_name='stock_locks', verbose_name="关联订单")
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='stock_locks', verbose_name="商品")
    product_name = models.CharField(max_length=255, verbose_name="商品名称")
    specification = models.CharField(max_length=100, blank=True, verbose_name="规格")
    required_qty = models.PositiveIntegerField(verbose_name="需求数量")
    locked_qty = models.PositiveIntegerField(default=0, verbose_name="已锁定数量")
    shortage_qty = models.PositiveIntegerField(default=0, verbose_name="缺货数量")
    status = models.CharField(max_length=20, choices=LOCK_STATUS, default='locked', verbose_name="状态")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="操作人")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "库存锁定"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.order.order_number}] {self.product_name} 需{self.required_qty} 锁{self.locked_qty} 缺{self.shortage_qty}"


class PurchaseOrder(models.Model):
    """采购单 - 库存不足时生成"""
    PURCHASE_STATUS = [
        ('pending', '待采购'),
        ('ordered', '已下单'),
        ('received', '已到货'),
        ('cancelled', '已取消'),
    ]

    purchase_number = models.CharField(max_length=50, unique=True, verbose_name="采购单号")
    order = models.ForeignKey('sales.SalesOrder', on_delete=models.SET_NULL, null=True, blank=True, related_name='purchase_orders', verbose_name="关联订单")
    order_note = models.TextField(blank=True, verbose_name="订单备注")
    status = models.CharField(max_length=20, choices=PURCHASE_STATUS, default='pending', verbose_name="采购状态")
    tracking_number = models.CharField(max_length=100, blank=True, verbose_name="物流单号")
    express_company = models.CharField(max_length=50, blank=True, verbose_name="快递公司")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="采购总额")
    note = models.TextField(blank=True, verbose_name="采购备注")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="创建人")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "采购单"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"采购单 {self.purchase_number}"


class PurchaseItem(models.Model):
    """采购明细（每种缺料可对应一个物流单号）"""
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items', verbose_name="采购单")
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, verbose_name="商品")
    product_name = models.CharField(max_length=255, verbose_name="商品名称")
    specification = models.CharField(max_length=100, blank=True, verbose_name="规格")
    required_qty = models.PositiveIntegerField(verbose_name="需采购数量")
    received_qty = models.PositiveIntegerField(default=0, verbose_name="已到货数量")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="采购单价")
    note = models.TextField(blank=True, verbose_name="备注")
    tracking_number = models.CharField(max_length=100, blank=True, verbose_name="物流单号")
    express_company = models.CharField(max_length=50, blank=True, verbose_name="快递公司")

    class Meta:
        verbose_name = "采购明细"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.product_name} x{self.required_qty}"


class ProductionOrder(models.Model):
    """生产单：采购全部到货后进入备料/组合包装环节，可登记损坏与空包，完成后提醒仓管出库与库存调整"""
    STATUS_CHOICES = [
        ('pending', '待备料'),
        ('preparing', '备料中'),
        ('producing', '生产中'),
        ('completed', '已完成'),
    ]

    purchase_order = models.OneToOneField(
        PurchaseOrder, on_delete=models.CASCADE, related_name='production_order',
        verbose_name='采购单'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='生产状态')
    note = models.TextField(blank=True, verbose_name='备注')
    damage_note = models.CharField(max_length=500, blank=True, verbose_name='损坏说明')
    damage_qty = models.PositiveIntegerField(default=0, verbose_name='损坏数量')
    empty_note = models.CharField(max_length=500, blank=True, verbose_name='空包说明')
    empty_qty = models.PositiveIntegerField(default=0, verbose_name='空包数量')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '生产单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"生产单 {self.purchase_order.purchase_number}"
