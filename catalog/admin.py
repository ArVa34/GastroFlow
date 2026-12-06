from django.contrib import admin

from .models import Category, Item


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "parent"]
    list_filter = ["parent"]


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "is_vegan", "is_spicy", "is_available"]
    list_filter = ["category", "is_vegan", "is_spicy", "is_available"]
    search_fields = ["name", "description"]