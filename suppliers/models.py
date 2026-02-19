from django.db import models
from django.conf import settings


class Supplier(models.Model):
    """供应商"""
    name = models.CharField(max_length=100, verbose_name="供应商名称")
    contact = models.CharField(max_length=50, blank=True, verbose_name="联系人")
    phone = models.CharField(max_length=30, blank=True, verbose_name="联系电话")
    address = models.TextField(blank=True, verbose_name="地址")
    note = models.TextField(blank=True, verbose_name="备注")
    is_active = models.BooleanField(default=True, verbose_name="启用")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "供应商"
        verbose_name_plural = verbose_name
        ordering = ['name']

    def __str__(self):
        return self.name


class ShipmentPhoto(models.Model):
    """物流/发货照片 - 供应商上传"""
    purchase_order = models.ForeignKey(
        'inventory.PurchaseOrder',
        on_delete=models.CASCADE,
        related_name='shipment_photos',
        verbose_name="采购单"
    )
    image = models.ImageField(upload_to='shipment_photos/%Y/%m/', verbose_name="照片")
    note = models.CharField(max_length=200, blank=True, verbose_name="备注")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="上传人"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "发货照片"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
