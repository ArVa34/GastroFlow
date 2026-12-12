from datetime import timedelta

from django.db.models import Avg, Count, DecimalField, ExpressionWrapper, F, Q, Sum
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from accounts.roles import staff_required
from catalog.models import ItemView, Rating
from orders.models import OrderItem

from .forms import AnalyticsFilterForm


def default_range():
    # The last 30 days, today included
    end = timezone.localdate()
    return end - timedelta(days=29), end


@staff_required
def dashboard(request):
    start, end = default_range()
    form = AnalyticsFilterForm(initial={"start": start, "end": end})
    return render(request, "analytics/dashboard.html", {"form": form})


@staff_required
def data(request):
    form = AnalyticsFilterForm(request.GET)
    if not form.is_valid():
        errors = " ".join(message for messages in form.errors.values() for message in messages)
        return JsonResponse({"error": errors}, status=400)

    default_start, default_end = default_range()
    start = form.cleaned_data["start"] or default_start
    end = form.cleaned_data["end"] or default_end
    category = form.cleaned_data["category"]

    # The rows each widget works on, limited to the chosen dates
    lines = OrderItem.objects.filter(order__created_at__date__range=(start, end))
    ratings = Rating.objects.filter(updated_at__date__range=(start, end))
    views = ItemView.objects.filter(viewed_at__date__range=(start, end))

    if category:
        # A main category also counts the products of its sub-categories
        in_category = Q(item__category=category) | Q(item__category__parent=category)
        lines = lines.filter(in_category)
        ratings = ratings.filter(in_category)
        views = views.filter(in_category)

    # price × quantity for each order line, worked out by the database
    line_total = ExpressionWrapper(
        F("price") * F("quantity"),
        output_field=DecimalField(max_digits=10, decimal_places=2),
    )

    # Widget 1: revenue per day (GROUP BY day)
    per_day = (
        lines.annotate(day=TruncDate("order__created_at"))
        .values("day")
        .annotate(revenue=Sum(line_total))
        .order_by("day")
    )
    revenue_by_day = {row["day"]: row["revenue"] for row in per_day}
    day_labels = []
    day_values = []
    day = start
    while day <= end:
        # Days with no sales get 0, so the line has one point per day
        day_labels.append(day.strftime("%d %b"))
        day_values.append(float(revenue_by_day.get(day, 0)))
        day += timedelta(days=1)

    # Widget 2: top 5 best sellers by units sold
    best_sellers = (
        lines.values("item__name")
        .annotate(sold=Sum("quantity"))
        .order_by("-sold")[:5]
    )

    # Widget 3: top 5 rated products
    top_rated = (
        ratings.values("item__name")
        .annotate(average=Avg("stars"), votes=Count("id"))
        .order_by("-average", "-votes")[:5]
    )

    # Widget 4: product views per category
    views_by_category = (
        views.values("item__category__name")
        .annotate(total=Count("id"))
        .order_by("-total")[:6]
    )

    # Headline numbers
    revenue = lines.aggregate(total=Sum(line_total))["total"] or 0
    order_count = lines.values("order").distinct().count()
    average_order = revenue / order_count if order_count else 0

    # JSON has no Decimal type, so money becomes text and chart values become floats
    return JsonResponse({
        "kpis": {
            "revenue": f"{revenue:.2f}",
            "orders": order_count,
            "average_order": f"{average_order:.2f}",
        },
        "revenue_by_day": {"labels": day_labels, "values": day_values},
        "best_sellers": {
            "labels": [row["item__name"] for row in best_sellers],
            "values": [row["sold"] for row in best_sellers],
        },
        "top_rated": {
            "labels": [row["item__name"] for row in top_rated],
            "values": [round(row["average"], 1) for row in top_rated],
        },
        "views_by_category": {
            "labels": [row["item__category__name"] for row in views_by_category],
            "values": [row["total"] for row in views_by_category],
        },
    })