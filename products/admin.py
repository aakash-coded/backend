from django.contrib import admin
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'stock_quantity', 'category', 'is_featured')
    list_filter = ('category', 'is_featured')
    search_fields = ('title', 'sku')
    prepopulated_fields = {'slug': ('title',)}
