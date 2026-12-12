from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Max, Sum
from django.shortcuts import redirect, render

from catalog.models import Item
from catalog.recommender import recommend_for

from .forms import ProfileForm, SignUpForm


def signup(request):
    # A logged-in user doesn't need to register again
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to GastroFlow, {user.first_name}!")
            # Redirect after a successful POST, so a page refresh can't send the form twice
            return redirect("accounts:dashboard")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    # instance=request.user: the form always edits the logged-in user, never another one
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile.html", {"form": form})

@login_required
def dashboard(request):
    user = request.user

    # Recently viewed, each product once: the time of the user's latest visit, newest first
    recently_viewed = (
        Item.objects.filter(views__user=user, is_available=True)
        .annotate(last_seen=Max("views__viewed_at"))
        .order_by("-last_seen")[:6]
    )
    my_ratings = user.ratings.select_related("item").order_by("-updated_at")[:6]
    recent_orders = user.orders.all()[:5]
    # Two numbers for the summary cards in one query
    order_stats = user.orders.aggregate(spent=Sum("total"), count=Count("id"))

    return render(request, "accounts/dashboard.html", {
        "recently_viewed": recently_viewed,
        "my_ratings": my_ratings,
        "recent_orders": recent_orders,
        "order_count": order_stats["count"],
        # Sum of no rows is None, so show 0 instead
        "total_spent": order_stats["spent"] or 0,
        "rating_count": user.ratings.count(),
        "recommendations": recommend_for(user),
    })