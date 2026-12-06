from django.shortcuts import render


def home(request):
    # The three steps are data, so the template loops over them instead of repeating HTML
    steps = [
        {"title": "1. Pick a template", "text": "Choose one of five menu designs made for restaurants, cafés and beach bars."},
        {"title": "2. Build your menu", "text": "Add your dishes and prices in GastroFlow Studio. Your menu goes live at its own link."},
        {"title": "3. Put it on the table", "text": "Order QR table cards, stands or stickers that open your menu with one scan."},
    ]
    return render(request, "core/home.html", {"steps": steps})


def privacy(request):
    return render(request, "core/privacy.html")