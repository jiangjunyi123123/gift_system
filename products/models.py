from django.db import models
from categories.models import Category  # 从独立分类应用导入


class ProductComposition(models.Model):
    """礼盒组成 - 礼盒与糖果/组件的对应关系（BOM）"""
    box_product = models.ForeignKey(
        'Product', on_delete=models.CASCADE, related_name='composition_as_box',
        verbose_name="礼盒商品"
    )
    component_product = models.ForeignKey(
        'Product', on_delete=models.CASCADE, related_name='composition_as_component',
        verbose_name="组成商品（如糖果）"
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="每盒用量")

    class Meta:
        verbose_name = "礼盒组成"
        verbose_name_plural = verbose_name
        unique_together = [['box_product', 'component_product']]
        ordering = ['box_product', 'component_product']

    def __str__(self):
        return f"{self.box_product.name} ← {self.component_product.name} x{self.quantity}"


class Product(models.Model):
    """商品表 - 对应Excel中的每一行数据"""
    # 基础信息
    brand = models.CharField(max_length=100, blank=True, verbose_name="品牌")
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name="商品分类"
    )
    product_code = models.CharField(max_length=50, verbose_name="货号")
    name = models.CharField(max_length=255, verbose_name="产品名称")

    # 规格信息
    specification = models.CharField(max_length=100, verbose_name="规格", blank=True)
    unit = models.CharField(max_length=20, verbose_name="单位", blank=True)

    # 价格库存
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="标准售价")
    stock_quantity = models.IntegerField(default=0, verbose_name="库存数量")

    # 其他信息
    description = models.TextField(blank=True, verbose_name="描述")
    notes = models.TextField(blank=True, verbose_name="备注")
    storage_location = models.CharField(max_length=100, blank=True, verbose_name="库位")
    image = models.ImageField(upload_to='products/', blank=True, verbose_name="商品图片")
    is_active = models.BooleanField(default=True, verbose_name="是否上架")
    is_sample = models.BooleanField(default=False, verbose_name="是否样品")

    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="修改时间")

    class Meta:
        verbose_name = "商品"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        if self.specification:
            return f"{self.name} ({self.specification}) - {self.product_code}"
        else:
            return f"{self.name} - {self.product_code}"


class ProductVariant(models.Model):
    """商品规格变体 - 同一商品的不同规格和价格"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants', verbose_name="商品")
    specification = models.CharField(max_length=100, verbose_name="规格名称", help_text="如：大号、红色、豪华版")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="规格价格")
    stock_quantity = models.IntegerField(default=0, verbose_name="规格库存")
    is_default = models.BooleanField(default=False, verbose_name="是否默认规格")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="修改时间")

    class Meta:
        verbose_name = "商品规格"
        verbose_name_plural = "商品规格"
        ordering = ['-is_default', 'specification']

    def __str__(self):
        return f"{self.product.name} - {self.specification} (¥{self.price})"