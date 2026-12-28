import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from app.models import Product
from app.products import products
from django.contrib.auth.models import User

user = User.objects.filter(is_superuser=True).first()
if not user:
    raise RuntimeError('No superuser found. Create a superuser before seeding products.')
print(f'Using user: {user.username}')


for p in products:
    image = p['image'].replace('/images/', '', 1) if p['image'].startswith('/images/') else p['image']
    product, created = Product.objects.update_or_create(
        name=p['name'],
        defaults={
            'user': user,
            'image': image,
            'brand': p['brand'],
            'category': p['category'],
            'description': p['description'],
            'rating': p['rating'],
            'numReviews': p['numReviews'],
            'price': p['price'],
            'countInStock': p['countInStock'],
        },
    )
    print(f'  {"Created" if created else "Updated"}: {product.name}')

print(f'\nTotal products now: {Product.objects.count()}')
