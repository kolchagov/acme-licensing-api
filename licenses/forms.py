from django import forms
from django.core.exceptions import ValidationError

from acme_licensing_api.forms import BootstrapForm
from acme_licensing_api.utils import parse_trial_code
from accounts.mixins import has_perm
from customers.models import Customer
from licenses.models import License
from trials.models import Trial


class LicenseForm(BootstrapForm, forms.ModelForm):
    trial_code = forms.CharField(
        label="Trial code",
        min_length=9,
        help_text="9+ digit code shown on the trial record.",
        error_messages={"required": "Trial code is required."},
    )

    def __init__(self, *args, user=None, **kwargs):
        # set before super(): BootstrapForm reads self.errors in __init__, which
        # runs clean_trial_code() and would otherwise be reset to None here
        self._trial = None # see clean_trial_code()
        super().__init__(*args, **kwargs)
        if user is not None and not has_perm(user, "licenses.change_license"):
            # users without global edit rights may only pick their own customers
            self.fields["customer"].queryset = Customer.objects.filter(owner=user)
        if self.instance.pk:
            self.initial["trial_code"] = self.instance.trial.trial_code

    def clean_trial_code(self):
        # extract trial code from form data and read real trial record
        code = self.cleaned_data["trial_code"]
        try:
            app_code, trial_id = parse_trial_code(code)
        except ValueError:
            raise ValidationError("Enter a valid trial code.")
        try:
            trial = Trial.objects.select_related("app").get(pk=trial_id, app__code=app_code)
        except Trial.DoesNotExist:
            raise ValidationError("No trial matches this code.")
        if self.instance.pk and trial != self.instance.trial:
            raise ValidationError("The trial of an existing license cannot be changed.")
        if License.objects.filter(trial=trial).exclude(pk=self.instance.pk).exists():
            raise ValidationError("A license already exists for this trial.")
        self._trial = trial # remember it for save()
        return code

    def save(self, commit=True):
        if hasattr(self, "_trial"):
            self.instance.trial = self._trial
        return super().save(commit)

    class Meta:
        model = License
        fields = ["trial_code", "customer", "version", "expiry_date"]
        labels = {
            "version": "Licensed version",
            "expiry_date": "Expiry date",
        }
        widgets = {
            "version": forms.TextInput(attrs={"placeholder": "1.2.3"}),
            "expiry_date": forms.DateInput(attrs={"type": "date"}),
        }
        error_messages = {
            "customer": {"required": "Customer is required."},
            "version": {"required": "Licensed version is required."},
        }
