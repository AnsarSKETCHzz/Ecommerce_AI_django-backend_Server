"""
Management command to seed the database with sample data.
Usage: python manage.py seed_database
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.users.models import User, Address
from apps.products.models import Product


class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE('🌱 Starting database seeding...\n'))
        
        with transaction.atomic():
            # Clear existing data
            self.stdout.write('🗑️  Clearing existing data...')
            User.objects.filter(email__in=['user@example.com', 'admin@example.com']).delete()
            Product.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✅ Existing data cleared\n'))
            
            # Create sample users
            self.stdout.write('👤 Creating sample users...')
            
            # Regular user
            regular_user = User.objects.create_user(
                email='user@example.com',
                name='John Doe',
                password='User@123456',
                role='user',
                phone='+91 9876543210'
            )
            
            # Create address for regular user
            Address.objects.create(
                user=regular_user,
                street='123 Main Street, Apartment 4B',
                city='Mumbai',
                state='Maharashtra',
                zip_code='400001',
                country='India',
                is_default=True
            )
            
            # Admin user
            admin_user = User.objects.create_user(
                email='admin@example.com',
                name='Admin User',
                password='Admin@123456',
                role='admin',
                phone='+91 9876543211'
            )
            
            # Create address for admin
            Address.objects.create(
                user=admin_user,
                street='456 Business Park, Tower A',
                city='Bangalore',
                state='Karnataka',
                zip_code='560001',
                country='India',
                is_default=True
            )
            
            self.stdout.write(self.style.SUCCESS('✅ Users created:'))
            self.stdout.write(f'   👤 Regular User: {regular_user.email}')
            self.stdout.write(f'   👑 Admin User: {admin_user.email}\n')
            
            # Create sample products
            self.stdout.write('📦 Creating sample products...')
            
            sample_products = [
                {
                    'name': 'AirPods Pro Max',
                    'description': 'Experience high-fidelity audio with the AirPods Pro Max. Features Active Noise Cancellation, Transparency mode, and spatial audio with dynamic head tracking.',
                    'category': 'Audio',
                    'price': 54900,
                    'original_price': 59900,
                    'rating': 4.8,
                    'reviews': 2341,
                    'main_image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80'],
                    'badge': 'Best Seller',
                    'badge_color': '#ffd166',
                    'stock': 50,
                    'brand': 'Apple',
                    'features': ['Active Noise Cancellation', 'Spatial Audio', '20-hour battery life'],
                    'specifications': {'Connectivity': 'Bluetooth 5.0', 'Battery Life': '20 hours', 'Weight': '384.8g'}
                },
                {
                    'name': 'Sony WH-1000XM5',
                    'description': 'Industry-leading noise cancellation with two processors controlling eight microphones. Magnificent sound, engineered to perfection.',
                    'category': 'Audio',
                    'price': 29990,
                    'original_price': 34990,
                    'rating': 4.7,
                    'reviews': 1892,
                    'main_image': 'https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=400&q=80'],
                    'badge': 'Top Rated',
                    'badge_color': '#43e97b',
                    'stock': 35,
                    'brand': 'Sony',
                    'features': ['Industry-leading NC', '30-hour battery', 'Multipoint connection'],
                    'specifications': {'Connectivity': 'Bluetooth 5.2', 'Battery Life': '30 hours', 'Weight': '250g'}
                },
                {
                    'name': 'MacBook Pro 14"',
                    'description': 'Supercharged by M3 Pro or M3 Max, MacBook Pro delivers exceptional performance for the most demanding workflows.',
                    'category': 'Laptops',
                    'price': 194900,
                    'original_price': 214900,
                    'rating': 4.9,
                    'reviews': 4120,
                    'main_image': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400&q=80'],
                    'badge': 'New',
                    'badge_color': '#6c63ff',
                    'stock': 20,
                    'brand': 'Apple',
                    'features': ['M3 Pro/Max chip', 'Liquid Retina XDR', '22-hour battery'],
                    'specifications': {'Processor': 'Apple M3 Pro', 'RAM': '18GB unified', 'Storage': '512GB SSD'}
                },
                {
                    'name': 'iPhone 15 Pro',
                    'description': 'The first iPhone to feature an aerospace-grade titanium design. A17 Pro chip enables unprecedented mobile gaming performance.',
                    'category': 'Smartphones',
                    'price': 134900,
                    'original_price': 139900,
                    'rating': 4.8,
                    'reviews': 9832,
                    'main_image': 'https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=400&q=80'],
                    'badge': 'Hot',
                    'badge_color': '#ff6b6b',
                    'stock': 100,
                    'brand': 'Apple',
                    'features': ['A17 Pro chip', 'Titanium design', '48MP camera'],
                    'specifications': {'Display': '6.1-inch Super Retina XDR', 'Processor': 'A17 Pro', 'Storage': '128GB'}
                },
                {
                    'name': 'Samsung Galaxy S24',
                    'description': 'Galaxy AI is here. Search like never before, get real-time interpretation on calls, and effortlessly edit photos.',
                    'category': 'Smartphones',
                    'price': 79999,
                    'original_price': 89999,
                    'rating': 4.6,
                    'reviews': 3201,
                    'main_image': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&q=80'],
                    'stock': 75,
                    'brand': 'Samsung',
                    'features': ['Galaxy AI', '50MP camera', '4000mAh battery'],
                    'specifications': {'Display': '6.2-inch Dynamic AMOLED 2X', 'Processor': 'Snapdragon 8 Gen 3', 'RAM': '8GB'}
                },
                {
                    'name': 'iPad Air M2',
                    'description': 'Light. Bright. Full of might. Supercharged by the Apple M2 chip. Features a stunning Liquid Retina display.',
                    'category': 'Tablets',
                    'price': 59900,
                    'original_price': 69900,
                    'rating': 4.7,
                    'reviews': 1452,
                    'main_image': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400&q=80'],
                    'badge': 'Sale',
                    'badge_color': '#ff6b6b',
                    'stock': 40,
                    'brand': 'Apple',
                    'features': ['M2 chip', 'Liquid Retina display', 'Touch ID'],
                    'specifications': {'Display': '10.9-inch Liquid Retina', 'Processor': 'Apple M2', 'Storage': '128GB'}
                },
                {
                    'name': 'Apple Watch Ultra 2',
                    'description': 'The most rugged and capable Apple Watch. Designed for outdoor adventure and endurance training.',
                    'category': 'Wearables',
                    'price': 89900,
                    'original_price': 99900,
                    'rating': 4.9,
                    'reviews': 872,
                    'main_image': 'https://images.unsplash.com/photo-1551816230-ef5deaed4a26?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1551816230-ef5deaed4a26?w=400&q=80'],
                    'badge': 'Premium',
                    'badge_color': '#ffd166',
                    'stock': 25,
                    'brand': 'Apple',
                    'features': ['49mm titanium case', '3000 nits display', '36-hour battery'],
                    'specifications': {'Case': '49mm Titanium', 'Display': 'Always-On Retina', 'Battery': '36 hours'}
                },
                {
                    'name': 'LG 4K OLED TV 55"',
                    'description': 'Experience perfect black and infinite contrast with OLED technology. α9 Gen6 AI Processor 4K for enhanced picture and sound.',
                    'category': 'TVs',
                    'price': 129999,
                    'original_price': 159999,
                    'rating': 4.8,
                    'reviews': 2110,
                    'main_image': 'https://images.unsplash.com/photo-1593784991095-a205069470b6?w=400&q=80',
                    'images': ['https://images.unsplash.com/photo-1593784991095-a205069470b6?w=400&q=80'],
                    'badge': 'Deal',
                    'badge_color': '#43e97b',
                    'stock': 15,
                    'brand': 'LG',
                    'features': ['4K OLED', 'α9 Gen6 AI', 'Dolby Vision IQ'],
                    'specifications': {'Display': '55-inch 4K OLED', 'Processor': 'α9 Gen6 AI', 'Refresh Rate': '120Hz'}
                }
            ]
            
            for product_data in sample_products:
                Product.objects.create(**product_data)
            
            self.stdout.write(self.style.SUCCESS(f'✅ {len(sample_products)} products created\n'))
        
        self.stdout.write(self.style.SUCCESS('╔════════════════════════════════════════════════════════╗'))
        self.stdout.write(self.style.SUCCESS('║              🎉 Database Seeding Complete!             ║'))
        self.stdout.write(self.style.SUCCESS('╠════════════════════════════════════════════════════════╣'))
        self.stdout.write(self.style.SUCCESS('║                                                        ║'))
        self.stdout.write(self.style.SUCCESS('║  Sample Login Credentials:                             ║'))
        self.stdout.write(self.style.SUCCESS('║                                                        ║'))
        self.stdout.write(self.style.SUCCESS('║  👤 Regular User:                                      ║'))
        self.stdout.write(self.style.SUCCESS('║     Email: user@example.com                            ║'))
        self.stdout.write(self.style.SUCCESS('║     Password: User@123456                              ║'))
        self.stdout.write(self.style.SUCCESS('║                                                        ║'))
        self.stdout.write(self.style.SUCCESS('║  👑 Admin User:                                        ║'))
        self.stdout.write(self.style.SUCCESS('║     Email: admin@example.com                           ║'))
        self.stdout.write(self.style.SUCCESS('║     Password: Admin@123456                             ║'))
        self.stdout.write(self.style.SUCCESS('║                                                        ║'))
        self.stdout.write(self.style.SUCCESS('╚════════════════════════════════════════════════════════╝\n'))
