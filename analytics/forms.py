from django import forms

from accounts.forms import BootstrapFormMixin
from catalog.models import Category


class DateInput(forms.DateInput):
    # Makes Django render <input type="date">, so the browser shows a date picker
    input_type = "date"


class AnalyticsFilterForm(BootstrapFormMixin, forms.Form):
    start = forms.DateField(required=False, label="From", widget=DateInput(format="%Y-%m-%d"))
    end = forms.DateField(required=False, label="To", widget=DateInput(format="%Y-%m-%d"))
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="All categories",
    )

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start")
        end = cleaned.get("end")
        if start and end:
            if start > end:
                raise forms.ValidationError("The start date must be before the end date.")
            # Keep the daily chart readable
            if (end - start).days > 365:
                raise forms.ValidationError("Choose a range of one year or less.")
        return cleaned