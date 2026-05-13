from django.core.management.base import BaseCommand
from store.models import Category, Product
from decimal import Decimal

class Command(BaseCommand):
    help = 'Creates demo data for the e-commerce store'
    
    def handle(self, *args, **options):
        # Create categories
        categories = [
            {'name': 'Electronics', 'slug': 'electronics', 'description': 'Electronic gadgets and devices'},
            {'name': 'Clothing', 'slug': 'clothing', 'description': 'Fashion and apparel'},
            {'name': 'Books', 'slug': 'books', 'description': 'Books and publications'},
            {'name': 'Home & Garden', 'slug': 'home-garden', 'description': 'Home decor and garden supplies'},
        ]
        
        for cat_data in categories:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'name': cat_data['name'],
                    'description': cat_data['description']
                }
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')
        
        # Create products
        electronics = Category.objects.get(slug='electronics')
        products = [
            {
                'category': electronics,
                'name': 'Smartphone X',
                'slug': 'smartphone-x',
                'description': 'Latest smartphone with amazing features',
                'price': Decimal('599.99'),
                'stock': 50,
                'is_available': True
            },
            {
                'category': electronics,
                'name': 'Laptop Pro',
                'slug': 'laptop-pro',
                'description': 'High-performance laptop for professionals',
                'price': Decimal('1299.99'),
                'stock': 30,
                'is_available': True
            },
            {
                'category': electronics,
                'name': 'Wireless Headphones',
                'slug': 'wireless-headphones',
                'description': 'Noise-cancelling wireless headphones',
                'price': Decimal('199.99'),
                'stock': 100,
                'is_available': True
            }
        ]
        
        for prod_data in products:
            product, created = Product.objects.get_or_create(
                slug=prod_data['slug'],
                defaults=prod_data
            )
            if created:
                self.stdout.write(f'Created product: {product.name}')
        
        self.stdout.write(self.style.SUCCESS('Successfully created demo data!'))