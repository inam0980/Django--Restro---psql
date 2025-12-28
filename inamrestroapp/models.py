from django.db import models
from django.contrib.auth.models import User




# -------------------------
# 1) CATEGORY TABLE
# -------------------------
class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='category/', blank=True, null=True)

    def __str__(self):
        return self.name


# -------------------------
# 2) MENU ITEMS TABLE
# -------------------------
class MenuItem(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=7, decimal_places=2)
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# -------------------------
# 3) ADD TO CART TABLE
# -------------------------
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.item.name}"


# -------------------------
# 4) ORDERS TABLE
# -------------------------
class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Preparing', 'Preparing'),
        ('Delivered', 'Delivered'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    payment_method = models.CharField(max_length=50, default='COD')
    utr_number = models.CharField(max_length=100, blank=True, null=True)
    order_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


# -------------------------
# 5) ORDER ITEMS TABLE
# -------------------------
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.item.name} ({self.quantity})"


# -------------------------
# 6) CONTACT MESSAGES TABLE
# -------------------------
class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# -------------------------
# 7) RESTAURANT GALLERY
# -------------------------
class GalleryImage(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='gallery/')
    is_active = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# -------------------------
# 8) PAYMENT QR CODE
# -------------------------
class PaymentQRCode(models.Model):
    title = models.CharField(max_length=200, default='Payment QR Code')
    qr_image = models.ImageField(upload_to='payment_qr/')
    upi_id = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# -------------------------
# 9) OFFER BANNER / CAROUSEL
# -------------------------
class OfferBanner(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='banners/')
    description = models.TextField(blank=True)
    link_url = models.CharField(max_length=500, blank=True, help_text="Optional link (e.g., /category/1/)")
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0, help_text="Display order (lower number shows first)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title


# -------------------------
# 10) OWNER PROFILE
# -------------------------
class OwnerProfile(models.Model):
    name = models.CharField(max_length=200, default='Chef Inam')
    title = models.CharField(max_length=200, default='Meet Our Chef')
    image = models.ImageField(upload_to='owner/')
    description = models.TextField(help_text='Tell about yourself and the restaurant')
    quote = models.TextField(blank=True, help_text='Your signature quote')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Owner Profile'
        verbose_name_plural = 'Owner Profile'

    def __str__(self):
        return self.name
