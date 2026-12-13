from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.forms import SignUpForm
from accounts.roles import staff_required
from catalog.models import Category, Item
from core.models import ContactMessage
from orders.models import Order

from .forms import CategoryForm, ItemForm, UserEditForm


# ---------- Shared helpers ----------

def edit_object(request, form_class, instance, title, list_url):
    """One create/edit page for every model: instance=None creates, an object edits."""
    if request.method == "POST":
        # request.FILES carries uploaded images; without it the ImageField stays empty
        form = form_class(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            obj = form.save()
            messages.success(request, f"“{obj}” was saved.")
            return redirect(list_url)
    else:
        form = form_class(instance=instance)
    return render(request, "backoffice/form.html", {
        "form": form,
        "title": title,
        "cancel_url": reverse(list_url),
    })


def delete_object(request, obj, list_url, protected_message, warning=""):
    """GET shows a confirmation page; only a POST deletes."""
    if request.method == "POST":
        name = str(obj)
        try:
            obj.delete()
            messages.success(request, f"“{name}” was deleted.")
        except ProtectedError:
            # on_delete=PROTECT refused: other records still point to this one
            messages.error(request, f"“{name}” can't be deleted. {protected_message}")
        return redirect(list_url)
    return render(request, "backoffice/confirm_delete.html", {
        "object": obj,
        "warning": warning,
        "cancel_url": reverse(list_url),
    })


# ---------- Overview ----------

@staff_required
def dashboard(request):
    return render(request, "backoffice/dashboard.html", {
        "item_count": Item.objects.count(),
        "category_count": Category.objects.count(),
        "user_count": User.objects.count(),
        "order_count": Order.objects.count(),
    })


# ---------- Products ----------

@staff_required
def item_list(request):
    q = request.GET.get("q", "").strip()
    items = Item.objects.select_related("category")
    if q:
        items = items.filter(Q(name__icontains=q) | Q(description__icontains=q))
    return render(request, "backoffice/item_list.html", {"items": items, "q": q})


@staff_required
def item_create(request):
    return edit_object(request, ItemForm, None, "Add product", "backoffice:item_list")


@staff_required
def item_edit(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return edit_object(request, ItemForm, item, f"Edit “{item}”", "backoffice:item_list")


@staff_required
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return delete_object(
        request, item, "backoffice:item_list",
        protected_message="It appears in customers' orders: untick “Is available” to stop selling it instead.",
    )


# ---------- Categories ----------

@staff_required
def category_list(request):
    categories = Category.objects.select_related("parent").annotate(product_count=Count("items"))
    return render(request, "backoffice/category_list.html", {"categories": categories})


@staff_required
def category_create(request):
    return edit_object(request, CategoryForm, None, "Add category", "backoffice:category_list")


@staff_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    return edit_object(request, CategoryForm, category, f"Edit “{category}”", "backoffice:category_list")


@staff_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    return delete_object(
        request, category, "backoffice:category_list",
        protected_message="Move or delete its products and sub-categories first.",
    )


# ---------- Users ----------

@staff_required
def user_list(request):
    q = request.GET.get("q", "").strip()
    # prefetch_related loads every user's groups in one extra query, not one per row
    accounts = User.objects.prefetch_related("groups").order_by("username")
    if q:
        accounts = accounts.filter(
            Q(username__icontains=q) | Q(email__icontains=q)
            | Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    return render(request, "backoffice/user_list.html", {"accounts": accounts, "q": q})


@staff_required
def user_create(request):
    # Same checks as the public sign-up: password rules and a unique email
    return edit_object(request, SignUpForm, None, "Add user", "backoffice:user_list")


@staff_required
def user_edit(request, pk):
    account = get_object_or_404(User, pk=pk)
    return edit_object(request, UserEditForm, account, f"Edit “{account}”", "backoffice:user_list")


@staff_required
def user_delete(request, pk):
    account = get_object_or_404(User, pk=pk)
    if account == request.user:
        messages.error(request, "You can't delete your own account.")
        return redirect("backoffice:user_list")
    if account.is_superuser and not request.user.is_superuser:
        messages.error(request, "Only a superuser can delete a superuser.")
        return redirect("backoffice:user_list")
    return delete_object(
        request, account, "backoffice:user_list",
        protected_message="Other records still use this account.",
        warning="Their orders, ratings and history will be deleted too.",
    )


# ---------- Contact messages ----------

@staff_required
def message_list(request):
    contact_messages = ContactMessage.objects.all()
    return render(request, "backoffice/message_list.html", {"contact_messages": contact_messages})


@staff_required
def message_delete(request, pk):
    contact_message = get_object_or_404(ContactMessage, pk=pk)
    return delete_object(
        request, contact_message, "backoffice:message_list",
        protected_message="Other records still use this message.",
    )