from django import forms
from django.contrib.auth.models import Group, User

from accounts.forms import BootstrapFormMixin
from catalog.models import Category, Item


class ItemForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Item
        fields = ["name", "category", "description", "price", "image", "is_digital", "is_available", "theme"]
        labels = {
            "is_digital": "Digital product or service (nothing to ship)",
            "is_available": "Is available (shown in the shop)",
            "theme": "Studio design (menu templates only)",
        }

    def clean(self):
        cleaned = super().clean()
        # A Studio design only makes sense on a digital product (a menu template)
        if cleaned.get("theme") and not cleaned.get("is_digital"):
            self.add_error("theme", "Only digital products (menu templates) can have a Studio design.")
        return cleaned


class CategoryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "parent"]
        labels = {"parent": "Main category (leave empty to create a main category)"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only main categories can be parents, so the tree stays two levels deep
        parents = Category.objects.filter(parent=None)
        if self.instance.pk:
            parents = parents.exclude(pk=self.instance.pk)  # never its own parent
        self.fields["parent"].queryset = parents

    def clean_parent(self):
        parent = self.cleaned_data["parent"]
        # A main category that already has sub-categories can't become a sub-category itself
        if parent and self.instance.pk and self.instance.children.exists():
            raise forms.ValidationError("This category has sub-categories, so it must stay a main category.")
        return parent


class UserEditForm(BootstrapFormMixin, forms.ModelForm):
    email = forms.EmailField(required=True)
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text="Tick “Studio members” to give this user Studio access.",
    )

    class Meta:
        model = User
        # No is_superuser: full rights are only given from Django's own admin
        fields = ["username", "first_name", "last_name", "email", "is_active", "is_staff", "groups"]
        labels = {
            "is_active": "Active (can log in)",
            "is_staff": "GastroFlow staff (back-office access)",
        }