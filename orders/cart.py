from decimal import Decimal

from catalog.models import Item

CART_KEY = "cart"
MAX_QUANTITY = 20


def get_cart(request):
    return request.session.get(CART_KEY, {})


def save_cart(request, cart):
    request.session[CART_KEY] = cart


def set_quantity(request, item, quantity):
    cart = get_cart(request)
    if item.is_digital:
        quantity = min(quantity, 1)  
    quantity = min(quantity, MAX_QUANTITY)
    if quantity > 0:
        cart[str(item.pk)] = quantity
    else:
        cart.pop(str(item.pk), None)
    save_cart(request, cart)


def cart_lines(request):
    """Returns the cart's lines and total, with prices read from the database."""
    cart = get_cart(request)
    items = Item.objects.filter(pk__in=cart.keys(), is_available=True)
    lines = []
    total = Decimal("0.00")
    for item in items:
        quantity = cart[str(item.pk)]
        subtotal = item.price * quantity
        lines.append({"item": item, "quantity": quantity, "subtotal": subtotal})
        total += subtotal
    return lines, total


def clear_cart(request):
    request.session[CART_KEY] = {}