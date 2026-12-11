from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import ItemFilterForm
from .models import Category, Item, ItemView, Rating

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
        # "is not None" so that a minimum of 0 still counts as a filter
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

    paginator = Paginator(items, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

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

    user_rating = 0
    if request.user.is_authenticated:
        # Every visit by a logged-in user is recorded for the dashboard and recommender
        ItemView.objects.create(user=request.user, item=item)
        own = Rating.objects.filter(user=request.user, item=item).first()
        if own:
            user_rating = own.stars

    # One query: the database works out the average and the number of ratings
    summary = item.ratings.aggregate(average=Avg("stars"), count=Count("id"))

    related = (
        Item.objects.filter(category=item.category, is_available=True)
        .exclude(pk=item.pk)[:3]
    )
    return render(request, "catalog/item_detail.html", {
        "item": item,
        "related": related,
        "rating_average": summary["average"],
        "rating_count": summary["count"],
        "user_rating": user_rating,
        "star_values": range(1, 6),
    })


@require_POST
def rate_item(request, pk):
    item = get_object_or_404(Item, pk=pk, is_available=True)
    # fetch asks for JSON; a normal form submit (JavaScript off) gets a redirect instead
    wants_json = "application/json" in request.headers.get("Accept", "")
    detail_url = reverse("catalog:item_detail", args=[item.pk])

    if not request.user.is_authenticated:
        if wants_json:
            return JsonResponse({"error": "Please log in to rate products."}, status=401)
        return redirect_to_login(detail_url)

    try:
        stars = int(request.POST.get("stars", ""))
    except ValueError:
        stars = 0
    if stars < 1 or stars > 5:
        if wants_json:
            return JsonResponse({"error": "A rating must be from 1 to 5 stars."}, status=400)
        messages.error(request, "A rating must be from 1 to 5 stars.")
        return redirect(detail_url)

    # First click creates the rating; a later click changes it
    Rating.objects.update_or_create(user=request.user, item=item, defaults={"stars": stars})
    summary = item.ratings.aggregate(average=Avg("stars"), count=Count("id"))

    if wants_json:
        return JsonResponse({
            "average": f"{summary['average']:.1f}",
            "count": summary["count"],
            "your_rating": stars,
        })
    messages.success(request, "Thanks, your rating was saved.")
    return redirect(detail_url)