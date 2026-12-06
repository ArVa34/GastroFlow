from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Item


def item_list(request, category_id=None):
    # select_related fetches each item's category in the same query (one JOIN),
    # instead of one extra query per product card
    items = Item.objects.filter(is_available=True).select_related("category")

    category = None
    if category_id:
        category = get_object_or_404(Category, pk=category_id)
        # A main category also shows the products of its sub-categories
        items = items.filter(Q(category=category) | Q(category__parent=category))

    # Only main categories; the template reaches their sub-categories through .children
    top_categories = Category.objects.filter(parent=None)

    return render(request, "catalog/item_list.html", {
        "items": items,
        "category": category,
        "top_categories": top_categories,
    })


def item_detail(request, pk):
    # 404 for a product that doesn't exist or is no longer for sale
    item = get_object_or_404(Item, pk=pk, is_available=True)
    related = (
        Item.objects.filter(category=item.category, is_available=True)
        .exclude(pk=item.pk)[:3]
    )
    return render(request, "catalog/item_detail.html", {"item": item, "related": related})