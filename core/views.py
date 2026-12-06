from django.shortcuts import render


def home(request):
    # The three steps are data, so the template loops over them instead of repeating HTML
    steps = [
        {"title": "1. Scan", "text": "Scan the QR code on your table to open the menu on your phone."},
        {"title": "2. Choose", "text": "Search dishes, filter by price or diet and add them to your cart."},
        {"title": "3. Order", "text": "Send the order to your table and rate the dishes you loved."},
    ]
    return render(request, "core/home.html", {"steps": steps})


def privacy(request):
    return render(request, "core/privacy.html")