from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout

from .models import Category, MenuItem, Cart, Order, OrderItem, ContactMessage

# -------------------------
# SIGNUP USER
# -------------------------
def signup_user(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "")
        last_name = request.POST.get("last_name", "")
        username = request.POST.get("username", "")
        email = request.POST.get("email", "")
        password1 = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")

        # Password check
        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return render(request, "website/signup.html")
        
        # Check if username exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, "website/signup.html")

        # Create user
        User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            first_name=first_name,
            last_name=last_name
        )
        
        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, "website/signup.html")


# -------------------------
# LOGIN USER
# -------------------------
def login_user(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(username=username, password=password)

        if user:
            login(request, user)
            return redirect('/')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "website/login.html")


# -------------------------
# LOGOUT USER
# -------------------------
def logout_user(request):
    logout(request)
    return redirect('/login/')


# ------------------------------
# Home Page → Show Categories
# ------------------------------
def home(request):
    from .models import OfferBanner, OwnerProfile
    categories = Category.objects.all()
    banners = OfferBanner.objects.filter(is_active=True)
    owner = OwnerProfile.objects.filter(is_active=True).first()
    return render(request, 'website/home.html', {
        'categories': categories,
        'banners': banners,
        'owner': owner,
    })


# ------------------------------
# Menu → Show Food Items
# ------------------------------
def menu_items(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    items = MenuItem.objects.filter(category=category, is_available=True)
    return render(request, 'website/menu_items.html', {'items': items})


# ------------------------------
# Add To Cart
# ------------------------------
@login_required(login_url='/login/')
def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        item=item,
    )

    if not created:
        cart_item.quantity += 1  
    cart_item.save()

    messages.success(request, "Item added to cart!")
    return redirect('view_cart')


# ------------------------------
# View Cart
# ------------------------------
@login_required(login_url='/login/')
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(i.item.price * i.quantity for i in cart_items)

    return render(request, 'website/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })


# ------------------------------
# Remove Item From Cart
# ------------------------------
@login_required(login_url='/login/')
def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()
    return redirect('view_cart')


# ------------------------------
# Checkout Page
# ------------------------------
@login_required(login_url='/login/')
def checkout(request):
    from .models import PaymentQRCode
    
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('view_cart')

    total = sum(i.item.price * i.quantity for i in cart_items)
    qr_code = PaymentQRCode.objects.filter(is_active=True).first()

    return render(request, 'website/checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'qr_code': qr_code,
    })


# ------------------------------
# Place Order
# ------------------------------
@login_required(login_url='/login/')
def place_order(request):
    if request.method != "POST":
        return redirect('checkout')
        
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('view_cart')

    total = sum(i.item.price * i.quantity for i in cart_items)
    payment_method = request.POST.get('payment_method', 'COD')
    utr_number = request.POST.get('utr_number', '')

    # Validate UTR for online payment
    if payment_method == 'Online' and not utr_number:
        messages.error(request, "Please enter UTR/Transaction number for online payment.")
        return redirect('checkout')

    order = Order.objects.create(
        user=request.user,
        total_amount=total,
        status="Pending",
        payment_method=payment_method,
        utr_number=utr_number if payment_method == 'Online' else None,
    )

    for cart_item in cart_items:
        OrderItem.objects.create(
            order=order,
            item=cart_item.item,
            quantity=cart_item.quantity,
            price=cart_item.item.price,
        )

    cart_items.delete()

    messages.success(request, "Order placed successfully!")
    return redirect('my_orders')


# ------------------------------
# Contact Form Save
# ------------------------------
def contact(request):
    if request.method == "POST":
        ContactMessage.objects.create(
            name=request.POST['name'],
            email=request.POST['email'],
            phone=request.POST['phone'],
            message=request.POST['message']
        )
        messages.success(request, "Thank you! We will contact you soon.")
        return redirect('contact')

    return render(request, 'website/contact.html')


# ------------------------------
# User Profile
# ------------------------------
@login_required(login_url='/login/')
def profile(request):
    return render(request, 'website/profile.html')


# ------------------------------
# My Orders
# ------------------------------
@login_required(login_url='/login/')
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-order_time')
    return render(request, 'website/orders.html', {'orders': orders})
