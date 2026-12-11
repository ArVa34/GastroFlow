from django import forms

from accounts.forms import BootstrapFormMixin

from .models import Order


class CheckoutForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["business_name", "address", "city", "phone"]
        labels = {"business_name": "Restaurant or business name"}

    def __init__(self, *args, needs_address=True, **kwargs):
        super().__init__(*args, **kwargs)
        # The address only matters when something physical has to be shipped
        self.fields["address"].required = needs_address
        self.fields["city"].required = needs_address