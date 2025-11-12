from django.contrib import admin
from .models import Customer, Category, Product, Order, OrderItem, ShippingAddress

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'digital')
    list_filter = ('category', 'digital')
    search_fields = ('name', 'category__name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'date_ordered', 'complete', 'transaction_id')
    list_filter = ('complete', 'date_ordered')
    search_fields = ('customer__name', 'transaction_id')
    ordering = ('-date_ordered',)
    readonly_fields = ('date_ordered',)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'order', 'quantity', 'date_added')
    list_filter = ('date_added',)
    search_fields = ('product__name', 'order__customer__name')


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email')
    search_fields = ('name', 'email')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'order', 'address', 'ville', 'secteur', 'arrondissement', 'pays', 'date_added')
    list_filter = ('pays', 'ville', 'date_added')
    search_fields = ('customer__username', 'address', 'ville', 'pays')
