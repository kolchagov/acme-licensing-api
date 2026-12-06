from django.utils import timezone
from rest_framework import serializers

from customers.models import Customer
from exceptionlog.models import ExceptionLog
from licenses.models import License
from products.models import Product
from trials.models import Trial


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"
        read_only_fields = ["owner"]


class TrialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trial
        fields = "__all__"
        read_only_fields = ["date_installed"]


class LicenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = License
        fields = "__all__"
        read_only_fields = ["license_date"]

    def validate_expiry_date(self, value):
        start = getattr(self.instance, "license_date", None) or timezone.localdate()
        if value and value < start:
            raise serializers.ValidationError(
                "Expiry date cannot be earlier than the license date."
            )
        return value

    def validate(self, attrs):
        trial = attrs.get("trial", getattr(self.instance, "trial", None))
        if trial is not None:
            duplicate = License.objects.filter(trial=trial)
            if self.instance is not None:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise serializers.ValidationError(
                    {"trial": "A license already exists for this trial."}
                )
        return attrs


class ExceptionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExceptionLog
        fields = "__all__"
        read_only_fields = ["timestamp", "ip"]
