from django.db.models import Avg, Count

from .models import Item, ItemView


def recommend_for(user, limit=4):
    """Products from the categories the user views most, that they haven't opened yet.
    Visitors and new users get the best-rated products instead."""
    available = Item.objects.filter(is_available=True)

    if user.is_authenticated:
        views = ItemView.objects.filter(user=user)
        # GROUP BY category: the user's 3 most-viewed categories
        top_categories = (
            views.values("item__category")
            .annotate(views=Count("id"))
            .order_by("-views")[:3]
        )
        category_ids = [row["item__category"] for row in top_categories]
        if category_ids:
            viewed_ids = views.values_list("item_id", flat=True)
            picks = available.filter(category__in=category_ids).exclude(pk__in=viewed_ids)[:limit]
            if picks:
                return list(picks)

    # Fallback: the best-rated products, ties broken by the number of ratings
    top_rated = (
        available.annotate(average=Avg("ratings__stars"), votes=Count("ratings"))
        .filter(votes__gt=0)
        .order_by("-average", "-votes")[:limit]
    )
    # If nobody has rated anything yet, show any products rather than an empty box
    return list(top_rated) or list(available[:limit])