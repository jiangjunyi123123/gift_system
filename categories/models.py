from django.db import models

class Category(models.Model):
    """商品分类表 - 处理类别和产品小类的层级关系"""
    CATEGORY_LEVELS = (
        (1, '一级分类（类别）'),
        (2, '二级分类（产品小类）'),
    )

    name = models.CharField(max_length=100, verbose_name="分类名称")
    level = models.IntegerField(choices=CATEGORY_LEVELS, default=1, verbose_name="分类级别")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                               verbose_name="上级分类", related_name='subcategories')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "商品分类"
        verbose_name_plural = verbose_name
        db_table = 'categories_category'  # 明确指定表名避免冲突

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} - {self.name}"
        return self.name

    def get_full_path(self):
        """获取完整分类路径"""
        if self.parent:
            return f"{self.parent.name} → {self.name}"
        return self.name