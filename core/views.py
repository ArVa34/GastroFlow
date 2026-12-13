from django.contrib import messages
from django.shortcuts import redirect, render

from catalog.models import Category, Item
from catalog.recommender import recommend_for

from .forms import ContactForm

# Questions and answers for the home page; the template loops over them
FAQS = [
    {
        "question": "What does buying a menu template give me?",
        "answer": "The design itself and access to GastroFlow Studio, the home of the templates you own.",
    },
    {
        "question": "Are the QR cards printed with my own code?",
        "answer": "Yes: every card, stand and sticker carries your menu's QR code and, if you want, the table number.",
    },
    {
        "question": "What's the difference between physical and digital products?",
        "answer": "Physical products are shipped to your restaurant. Templates and services are digital, so no address is needed.",
    },
    {
        "question": "Can you set everything up for me?",
        "answer": "Yes. The done-for-you setup service types in your dishes, styles your template and tests your QR code.",
    },
    {
        "question": "Is the payment real?",
        "answer": "No. GastroFlow is a student project, so checkout is simulated and no money is taken.",
    },
]


def home(request):
    # The three steps are data, so the template loops over them instead of repeating HTML
    steps = [
        {"title": "Pick a template", "text": "Choose one of five menu designs made for restaurants, cafés and beach bars."},
        {"title": "Build your menu", "text": "Buying a template unlocks GastroFlow Studio, the home of your menu designs."},
        {"title": "Put it on the table", "text": "Order QR table cards, stands or stickers that open your menu with one scan."},
    ]
    available = Item.objects.filter(is_available=True)
    return render(request, "core/home.html", {
        "steps": steps,
        "faqs": FAQS,
        # Visitors get the top-rated products; logged-in users get their own picks
        "recommendations": recommend_for(request.user),
        # Real numbers from the database for the line under the hero buttons
        "template_count": available.exclude(theme="").count(),
        "physical_count": available.filter(is_digital=False).count(),
        # The category that holds the menu templates, for the "See menu templates" button
        "templates_category": Category.objects.filter(items__theme__gt="").distinct().first(),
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