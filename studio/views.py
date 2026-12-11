from django.shortcuts import render

from accounts.roles import studio_required


@studio_required
def index(request):
    # Section 14 turns this into the menu builder
    return render(request, "studio/index.html")