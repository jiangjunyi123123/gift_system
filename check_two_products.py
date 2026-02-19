# -*- coding: utf-8 -*-
"""检查 puladaGRTFT / FZSYZ 的图片在数据库和 API 中的情况"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()
from products.models import Product
from products.serializers import ProductListSerializer

# 模拟 API 返回的 image_url（无 request 时用 .url）
for code in ['puladaGRTFT', 'FZSYZ']:
    p = Product.objects.filter(product_code=code).first()
    if not p:
        print('no product', code)
        continue
    ser = ProductListSerializer(p, context={'request': None})
    d = ser.data
    print('code=%s id=%s name=%s' % (code, p.id, p.name))
    print('  image field=%s' % (getattr(p.image, 'name', None)))
    print('  image_url from serializer=%s' % d.get('image_url'))
    print('  path exists=%s' % (os.path.exists(p.image.path) if p.image else False))
