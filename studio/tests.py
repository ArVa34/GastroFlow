from django.shortcuts import render

from accounts.roles import studio_required


@studio_required
def index(request):
    return render(request, "studio/index.html")