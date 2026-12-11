from .cart import get_cart


def cart_count(request):
    # Number of items in the cart, for the badge in the navbar
    return {"cart_count": sum(get_cart(request).values())}