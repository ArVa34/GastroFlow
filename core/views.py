from django.contrib import messages
from django.shortcuts import redirect, render

from catalog.recommender import recommend_for

from .forms import ContactForm


def home(request):
    # The three steps are data, so the template loops over them instead of repeating HTML
    steps = [
        {"title": "1. Pick a template", "text": "Choose one of five menu designs made for restaurants, cafés and beach bars."},
        {"title": "2. Build your menu", "text": "Add your dishes and prices in GastroFlow Studio. Your menu goes live at its own link."},
        {"title": "3. Put it on the table", "text": "Order QR table cards, stands or stickers that open your menu with one scan."},
    ]
    return render(request, "core/home.html", {
        "steps": steps,
        # Visitors get the top-rated products; logged-in users get their own picks
        "recommendations": recommend_for(request.user),
    })


def privacy(request):
    return render(request, "core/privacy.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! We received your message and will reply by email.")
            # Post/Redirect/Get: a refresh can't send the message twice
            return redirect("core:contact")
    else:
        # Logged-in users don't need to type their name and email again
        initial = {}
        if request.user.is_authenticated:
            initial = {
                "name": request.user.get_full_name(),
                "email": request.user.email,
            }
        form = ContactForm(initial=initial)
    return render(request, "core/contact.html", {"form": form})