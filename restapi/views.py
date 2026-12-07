from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.mixins import has_perm
from customers.models import Customer
from licenses.models import License
from products.models import Product
from trials.models import Trial
from .serializers import (
    CustomerSerializer,
    ExceptionLogSerializer,
    LicenseSerializer,
    ProductSerializer,
    TrialSerializer,
)


class ListProductView(APIView):
    permission_classes = [AllowAny]

    def apply_query_params(self, queryset, query_params):
        code = query_params.get("code")
        app_name = query_params.get("name")
        if code:
            queryset = queryset.filter(code__iexact=code)
        if app_name:
            queryset = queryset.filter(name__icontains=app_name)
        return queryset

    def get(self, req):
        products = self.apply_query_params(Product.objects.all(), req.query_params)
        return Response({"products": ProductSerializer(products, many=True).data})

    def post(self, req):
        if not has_perm(req.user, "products.add_product"):
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        product = Product.objects.filter(code__iexact=req.data.get("code", "")).first()
        serializer = ProductSerializer(product, data=req.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK if product else status.HTTP_201_CREATED)


class ListCustomerView(APIView):
    permission_classes = [IsAuthenticated]

    def apply_query_params(self, queryset, query_params):
        uic = query_params.get("uic")
        customer_name = query_params.get("name")
        if uic:
            queryset = queryset.filter(uic=uic)
        if customer_name:
            queryset = queryset.filter(name__iexact=customer_name)
        return queryset

    def get_queryset(self, req):
        customers = Customer.objects.all()
        if not has_perm(req.user, "customers.change_customer"):
            customers = customers.filter(owner=req.user)
        return customers

    def get(self, req):
        # if user is distributor can view only own customers
        customers = self.get_queryset(req)
        # apply extra filtering
        customers = self.apply_query_params(customers, req.query_params)
        return Response({"customers": CustomerSerializer(customers, many=True).data})

    def post(self, req):
        customers = self.get_queryset(req)
        uic = req.data.get("uic", "")
        customer = customers.filter(uic=uic).first() if uic else None
        if customer is None and req.data.get("name"):
            customer = customers.filter(name__iexact=req.data["name"]).first()
        serializer = CustomerSerializer(customer, data=req.data)
        serializer.is_valid(raise_exception=True)
        if not has_perm(req.user, "customers.change_customer"):
            serializer.save(owner=req.user) # set owner
        else:
            serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK if customer else status.HTTP_201_CREATED)

    def put(self, req):
        customer = get_object_or_404(self.get_queryset(req), pk=req.query_params.get("id"))
        serializer = CustomerSerializer(customer, data=req.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, req):
        customer = get_object_or_404(self.get_queryset(req), pk=req.query_params.get("id"))
        serializer = CustomerSerializer(customer, data=req.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


    def delete(self, req):
        customer = get_object_or_404(self.get_queryset(req), pk=req.query_params.get("id"))
        if customer.licenses.exists(): # can't delete customer who has licenses
            return Response({"detail": "Customer has licenses."}, status=status.HTTP_409_CONFLICT)
        customer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TrialCheckView(APIView):
    #trial lookup/report by device serial number (path is mandatory).

    permission_classes = [AllowAny]

    def get(self, req, sn):
        trials = Trial.objects.select_related("app").filter(device_sn__iexact=sn)
        code = req.query_params.get("code")
        if code:
            trials = trials.filter(app__code__iexact=code)
        if not trials.exists():
            return Response({"detail": "Trial not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"trials": TrialSerializer(trials, many=True).data})

    # client app reports a trial install; serial must match the path
    def post(self, req, sn):
        serializer = TrialSerializer(data={**req.data, "device_sn": sn})
        serializer.is_valid(raise_exception=True)
        trial, created = Trial.objects.get_or_create(
            device_sn=serializer.validated_data["device_sn"],
            app=serializer.validated_data["app"],
            defaults={"details": serializer.validated_data.get("details", "")},
        )
        return Response(TrialSerializer(trial).data, status=status.HTTP_201_CREATED)


class TrialDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def update_trial_details(self, req, pk, is_patch = False):
        if not has_perm(req.user, "trials.change_trial"):
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        trial = get_object_or_404(Trial, pk=pk)
        serializer = TrialSerializer(trial, data=req.data, partial=is_patch)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def put(self, req, pk):
        return self.update_trial_details(req, pk)

    def patch(self, req, pk):
        return  self.update_trial_details(req, pk, True)

    def delete(self, req, pk):
        if not has_perm(req.user, "trials.delete_trial"):
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        get_object_or_404(Trial, pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ListLicenseView(APIView):
    permission_classes = [IsAuthenticated]

    def get_queryset(self, req):
        licenses = License.objects.select_related("customer", "trial__app")
        if not has_perm(req.user, "licenses.change_license"):
            licenses = licenses.filter(customer__owner=req.user)
        return licenses

    def get(self, req):
        return Response({"licenses": LicenseSerializer(self.get_queryset(req), many=True).data})

    def post(self, req):
        serializer = LicenseSerializer(data=req.data)
        serializer.is_valid(raise_exception=True)
        customer = serializer.validated_data["customer"]
        if not has_perm(req.user, "licenses.change_license") and customer.owner_id != req.user.pk:
            return Response({"detail": "Not your customer."}, status=status.HTTP_403_FORBIDDEN)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, req):
        if not has_perm(req.user, "licenses.delete_license"):
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        get_object_or_404(License, pk=req.query_params.get("id")).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class LicenseValidateView(APIView):
    """Installed client checks its own licence: ?sn=&product=A01"""

    permission_classes = [AllowAny]

    def get(self, req):
        sn = req.query_params.get("sn", "")
        product = req.query_params.get("product", "")
        if not sn or not product:
            return Response({"detail": "Provide sn and product."}, status=status.HTTP_400_BAD_REQUEST)
        trial = Trial.objects.filter(device_sn__iexact=sn, app__code__iexact=product).first()
        license_obj = License.objects.filter(trial=trial).first() if trial else None
        if license_obj is None or (
            license_obj.expiry_date and license_obj.expiry_date < timezone.localdate()
        ):
            return Response({"valid": False}, status=status.HTTP_404_NOT_FOUND)
        return Response({"valid": True, "license": LicenseSerializer(license_obj).data})


class ListEventView(APIView):
    permission_classes = [AllowAny]

    # no GET or DELETE API access to exception event logs, client apps can only POST new events

    def post(self, req):
        serializer = ExceptionLogSerializer(data=req.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(ip=req.META.get("REMOTE_ADDR")) # write remote address
        return Response(serializer.data, status=status.HTTP_201_CREATED)
