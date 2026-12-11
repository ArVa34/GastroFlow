from django.contrib import admin

from .models import Category, Item, ItemView, Rating

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "parent"]
    list_filter = ["parent"]


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "is_digital", "theme", "is_available"]
    list_filter = ["category", "is_digital", "is_available"]
    search_fields = ["name", "description"]


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ["item", "user", "stars", "updated_at"]
    list_filter = ["stars"]


@admin.register(ItemView)
class ItemViewAdmin(admin.ModelAdmin):
    list_display = ["item", "user", "viewed_at"]