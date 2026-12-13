from django import forms

from accounts.forms import BootstrapFormMixin

from .models import ContactMessage


class ContactForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        labels = {"name": "Your name", "email": "Your email"}
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        # Very short messages are usually empty or accidental
        if len(message) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return message