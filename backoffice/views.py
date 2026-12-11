from django.shortcuts import render

from accounts.roles import staff_required


@staff_required
def dashboard(request):
    return render(request, "backoffice/dashboard.html")