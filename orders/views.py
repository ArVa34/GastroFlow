from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.roles import STUDIO_GROUP
from catalog.models import Item

from .cart import cart_lines, clear_cart, get_cart, set_quantity
from .forms import CheckoutForm
from .models import Order, OrderItem


def read_quantity(request):
    try:
        return int(request.POST.get("quantity", 1))
    except ValueError:
        return 1


@require_POST
def cart_add(request, item_id):
    item = get_object_or_404(Item, pk=item_id, is_available=True)
    current = get_cart(request).get(str(item.pk), 0)
    set_quantity(request, item, current + max(read_quantity(request), 1))
    messages.success(request, f"{item.name} was added to your cart.")
    return redirect("orders:cart")


@require_POST
def cart_update(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    set_quantity(request, item, max(read_quantity(request), 0))
    return redirect("orders:cart")


@require_POST
def cart_remove(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    set_quantity(request, item, 0)
    messages.info(request, f"{item.name} was removed from your cart.")
    return redirect("orders:cart")


def cart_detail(request):
    lines, total = cart_lines(request)
    return render(request, "orders/cart.html", {"lines": lines, "total": total})


@login_required
def checkout(request):
    lines, total = cart_lines(request)
    if not lines:
        messages.info(request, "Your cart is empty.")
        return redirect("orders:cart")

    needs_address = any(not line["item"].is_digital for line in lines)
    buys_template = any(line["item"].theme for line in lines)

    if request.method == "POST":
        form = CheckoutForm(request.POST, needs_address=needs_address)
        if form.is_valid():
            # The order, its lines and the Studio access are saved together, or not at all
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user  # set by the server, never by the browser
                order.total = total
                order.save()
                for line in lines:
                    OrderItem.objects.create(
                        order=order,
                        item=line["item"],
                        quantity=line["quantity"],
                        price=line["item"].price,
                    )
                if buys_template:
                    group = Group.objects.get(name=STUDIO_GROUP)
                    request.user.groups.add(group)

            clear_cart(request)
            messages.success(request, f"Thank you! {order} has been placed.")
            if buys_template:
                messages.success(request, "GastroFlow Studio is now unlocked: build your menu from the Studio link.")
            # Post/Redirect/Get: a refresh can't place the order twice
            return redirect("orders:order_detail", pk=order.pk)
    else:
        form = CheckoutForm(needs_address=needs_address)

    return render(request, "orders/checkout.html", {
        "form": form,
        "lines": lines,
        "total": total,
        "needs_address": needs_address,
    })


@login_required
def order_list(request):
    orders = request.user.orders.all()
    return render(request, "orders/order_list.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    # Filtered by owner: another customer's order number gives 404
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})