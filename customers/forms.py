from django import forms

from acme_licensing_api.forms import BootstrapForm
from customers.models import Customer


class CustomerForm(BootstrapForm, forms.ModelForm):

    def clean(self):
        cleaned = super().clean()
        uic = (cleaned.get("uic") or "").strip()
        vat = (cleaned.get("vat") or "").strip().upper()
        cleaned["uic"] = uic
        cleaned["vat"] = vat
        # Bulgarian VAT numbers are 11-15 chars (two letters + 9-13 digits)
        if vat.startswith("BG") and len(uic) == 9 and not 11 <= len(vat) <= 15:
            self.add_error("vat", "VAT number must be between 11 and 15 characters.")
        return cleaned

    class Meta:
        model = Customer
        fields = ["name", "address", "contact_person", "uic", "vat", "phone", "email"]
        labels = {
            "name": "Customer name",
            "address": "Billing address",
            "uic": "UIC",
            "vat": "VAT number, if company is registered",
            "phone": "Phone number",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Techno Market Ltd."}),
            "address": forms.TextInput(attrs={"placeholder": "12 Vitosha Blvd., Sofia"}),
            "contact_person": forms.TextInput(attrs={"placeholder": "Ivan Petrov"}),
            "uic": forms.TextInput(attrs={"placeholder": "9 to 13 digits"}),
            "vat": forms.TextInput(attrs={"placeholder": "BG203456789"}),
            "phone": forms.TextInput(attrs={"placeholder": "+359 2 9876543"}),
            "email": forms.EmailInput(attrs={"placeholder": "office@company.bg"}),
        }
        error_messages = {
            "name": {"required": "Customer name is required."},
            "contact_person": {"required": "Contact person is required."},
            "uic": {"required": "UIC is required."},
            "phone": {"required": "Phone number is required."},
            "email": {
                "required": "Email is required.",
                "invalid": "Enter a valid email address.",
            },
        }
