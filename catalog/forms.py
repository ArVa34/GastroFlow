from django import forms


class ItemFilterForm(forms.Form):
    TYPE_CHOICES = [
        ("", "All types"),
        ("physical", "Physical products"),
        ("digital", "Digital products and services"),
    ]
    SORT_CHOICES = [
        ("", "Name (A–Z)"),
        ("price_asc", "Price: low to high"),
        ("price_desc", "Price: high to low"),
    ]

    # required=False everywhere: an empty filter means "don't filter"
    q = forms.CharField(
        required=False,
        max_length=100,
        label="Search",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Name or description"}),
    )
    product_type = forms.ChoiceField(
        required=False,
        choices=TYPE_CHOICES,
        label="Type",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    min_price = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=7,
        decimal_places=2,
        label="Min price (€)",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
    )
    max_price = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=7,
        decimal_places=2,
        label="Max price (€)",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
    )
    sort = forms.ChoiceField(
        required=False,
        choices=SORT_CHOICES,
        label="Sort by",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean(self):
        # Runs after each field is checked on its own: compare the two prices
        cleaned = super().clean()
        low = cleaned.get("min_price")
        high = cleaned.get("max_price")
        if low is not None and high is not None and low > high:
            self.add_error("max_price", "Max price must be higher than min price.")
        return cleaned