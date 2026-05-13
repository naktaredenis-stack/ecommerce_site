from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout as auth_logout
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Product, Category, Cart, CartItem, Order, OrderItem, Profile
from .forms import RegistrationForm, CheckoutForm, UserUpdateForm, ProfileUpdateForm
from django.contrib.auth.models import User
import uuid
from django.db.models import Q, Count, Sum

# ==================== CART FUNCTIONS ====================

def get_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, created = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart

def cart_view(request):
    cart = get_cart(request)
    return render(request, 'store/cart.html', {'cart': cart})

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    quantity = int(request.POST.get('quantity', 1))
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True, 
            'cart_count': cart.get_total_items(),
            'cart_total': str(cart.get_total_price()),
            'message': f'{product.name} added to cart!'
        })
    
    messages.success(request, f'{product.name} added to cart!')
    return redirect('store:cart')

def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
    else:
        cart_item.delete()
    
    messages.success(request, 'Cart updated successfully!')
    return redirect('store:cart')

def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    messages.success(request, 'Item removed from cart!')
    return redirect('store:cart')

def cart_count(request):
    cart = get_cart(request)
    return {'cart_count': cart.get_total_items() if cart else 0}

# ==================== REGISTRATION ====================

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken!')
            return redirect('register')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return redirect('register')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        Profile.objects.create(user=user)
        login(request, user)
        messages.success(request, f'Welcome {username}! Registration successful.')
        return redirect('store:home')
    
    return render(request, 'store/register.html')

# ==================== HOME PAGE ====================

def home(request):
    featured_products = Product.objects.filter(is_available=True).order_by('-created_at')[:8]
    categories = Category.objects.annotate(
        product_count=Count('products', filter=Q(products__is_available=True))
    ).filter(product_count__gt=0)
    best_sellers = Product.objects.filter(is_available=True, orderitem__isnull=False).annotate(
        order_count=Count('orderitem')
    ).order_by('-order_count')[:4]
    recent_products = Product.objects.filter(is_available=True).order_by('-created_at')[:4]
    total_products = Product.objects.filter(is_available=True).count()
    total_categories = Category.objects.count()
    total_orders = Order.objects.count()
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
        'best_sellers': best_sellers,
        'recent_products': recent_products,
        'total_products': total_products,
        'total_categories': total_categories,
        'total_orders': total_orders,
    }
    return render(request, 'store/home.html', context)

# ==================== STATIC PAGES ====================

def about(request):
    company_info = {
        'name': 'E-Commerce Store',
        'founded': 2024,
        'mission': 'To provide high-quality products at affordable prices with exceptional customer service.',
        'vision': 'To become the most trusted online shopping destination worldwide.',
        'values': ['Customer First', 'Quality Assurance', 'Innovation', 'Integrity', 'Sustainability'],
        'story': 'Founded in 2024, E-Commerce Store started with a simple mission: to make online shopping easy, affordable, and enjoyable for everyone.',
        'team_members': [
            {'name': 'John Smith', 'role': 'CEO & Founder', 'bio': 'Former tech executive with 15+ years experience'},
            {'name': 'Sarah Johnson', 'role': 'Operations Director', 'bio': 'Expert in supply chain management'},
            {'name': 'Mike Chen', 'role': 'Head of Technology', 'bio': 'Full-stack developer and AI enthusiast'},
        ],
        'stats': {'customers': '10,000+', 'products': '500+', 'orders': '25,000+', 'countries': '50+'}
    }
    return render(request, 'store/about.html', {'company': company_info})

def contact(request):
    if request.method == 'POST':
        messages.success(request, 'Thank you for your message! We will get back to you soon.')
        return redirect('store:contact')
    return render(request, 'store/contact.html')

def faq(request):
    faqs = [
        {'question': 'How do I track my order?', 'answer': 'You can track your order by logging into your account and visiting the Order History section.'},
        {'question': 'What is your return policy?', 'answer': 'We offer a 30-day return policy for most items.'},
        {'question': 'Do you offer international shipping?', 'answer': 'Yes, we ship to over 50 countries worldwide.'},
        {'question': 'How can I change or cancel my order?', 'answer': 'You can cancel or modify your order within 2 hours of placing it.'},
        {'question': 'What payment methods do you accept?', 'answer': 'We accept all major credit cards, PayPal, and Apple Pay.'},
        {'question': 'How long does shipping take?', 'answer': 'Standard shipping takes 3-7 business days.'}
    ]
    return render(request, 'store/faq.html', {'faqs': faqs})

def privacy_policy(request):
    return render(request, 'store/privacy_policy.html')

def terms_conditions(request):
    return render(request, 'store/terms_conditions.html')

# ==================== PRODUCTS ====================

def product_list(request, category_slug=None):
    category = None
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()
    
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    products = paginator.get_page(page)
    
    context = {'products': products, 'category': category, 'categories': categories}
    return render(request, 'store/product_list.html', context)

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_available=True)
    return render(request, 'store/product_detail.html', {'product': product})

# ==================== CHECKOUT & ORDERS ====================

@login_required
def checkout(request):
    cart = get_cart(request)
    
    if cart.items.count() == 0:
        messages.warning(request, 'Your cart is empty!')
        return redirect('store:cart')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.order_number = str(uuid.uuid4()).replace('-', '')[:15]
            order.total_amount = cart.get_total_price()
            order.save()
            
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )
            
            cart.items.all().delete()
            messages.success(request, f'Order placed successfully! Order number: {order.order_number}')
            return redirect('store:order_confirmation', order_id=order.id)
    else:
        form = CheckoutForm(initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })
    
    return render(request, 'store/checkout.html', {'form': form, 'cart': cart})

@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_confirmation.html', {'order': order})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})

# ==================== USER PROFILE ====================

@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    user_form = UserUpdateForm(instance=request.user)
    profile_form = ProfileUpdateForm(instance=profile)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('store:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    
    context = {'user_form': user_form, 'profile_form': profile_form}
    return render(request, 'store/profile.html', context)

@login_required
def dashboard(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    user = request.user
    orders = Order.objects.filter(user=user).order_by('-created_at')[:5]
    total_orders = Order.objects.filter(user=user).count()
    total_spent = Order.objects.filter(user=user, status='delivered').aggregate(total=Sum('total_amount'))['total'] or 0
    pending_orders = Order.objects.filter(user=user, status='pending').count()
    
    context = {
        'user': user,
        'profile': profile,
        'orders': orders,
        'total_orders': total_orders,
        'total_spent': total_spent,
        'pending_orders': pending_orders,
    }
    return render(request, 'store/dashboard.html', context)

# ==================== LOGOUT ====================

def custom_logout(request):
    auth_logout(request)
    messages.success(request, 'You have been successfully logged out!')
    return redirect('store:home')