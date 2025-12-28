from django.contrib import admin
from .models import Category, MenuItem, Cart, Order, OrderItem, ContactMessage, GalleryImage, PaymentQRCode, OfferBanner, OwnerProfile

admin.site.register(Category)
admin.site.register(MenuItem)
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(ContactMessage)
admin.site.register(GalleryImage)
admin.site.register(PaymentQRCode)
admin.site.register(OfferBanner)
admin.site.register(OwnerProfile)
