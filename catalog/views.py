from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .forms import ItemFilterForm
from .models import Category, Item

# Whitelist: the user picks a key, the code decides the real field to sort by
SORT_OPTIONS = {
    "price_asc": "price",
    "price_desc": "-price",
}


def item_list(request, category_id=None):
    # select_related fetches each item's category in the same query (one JOIN),
    # instead of one extra query per product card
    items = Item.objects.filter(is_available=True).select_related("category")

    category = None
    if category_id:
        category = get_object_or_404(Category, pk=category_id)
        # A main category also shows the products of its sub-categories
        items = items.filter(Q(category=category) | Q(category__parent=category))

    # Filters come from the URL (GET), so a search can be bookmarked and shared
    form = ItemFilterForm(request.GET)
    query = ""
    if form.is_valid():
        data = form.cleaned_data
        query = data["q"]
        if query:
            # Search the name OR the description, ignoring upper/lower case
            items = items.filter(Q(name__icontains=query) | Q(description__icontains=query))
        if data["min_price"] is not None:
            items = items.filter(price__gte=data["min_price"])
        if data["max_price"] is not None:
            items = items.filter(price__lte=data["max_price"])
        if data["product_type"] == "physical":
            items = items.filter(is_digital=False)
        elif data["product_type"] == "digital":
            items = items.filter(is_digital=True)
        if data["sort"]:
            items = items.order_by(SORT_OPTIONS[data["sort"]])

    # 9 products per page 
    paginator = Paginator(items, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Only main categories
    top_categories = Category.objects.filter(parent=None)

    return render(request, "catalog/item_list.html", {
        "page_obj": page_obj,
        "form": form,
        "query": query,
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