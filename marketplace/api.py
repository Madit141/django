import time
import pyotp

from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Max, Min, Q
from rest_framework import mixins, serializers
from rest_framework.decorators import action 
from rest_framework.response import Response
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from rest_framework.permissions import IsAuthenticated, BasePermission, SAFE_METHODS
from django.http import HttpResponse
from openpyxl import Workbook
from marketplace.permissions import TOTPRequiredForEdit

from marketplace.models import Product, ProductType, Customer, Order, OrderItem, ProductImage, Profile
from marketplace.serializers import (
    CustomerSerializer,
    OrderItemSerializer,
    OrderSerializer,
    ProductSerializer,
    ProductTypeSerializer,
    ProductImageSerializer,
    UserSerializer,
)

TOTP_LIFETIME_SECONDS = 300

class IsOwnerOrAdminOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_superuser or obj.user == request.user
    

class ProductsViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdminOrReadOnly, TOTPRequiredForEdit]

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser:
            user_filter = self.request.query_params.get("user")
            if user_filter:
                qs = qs.filter(user=user_filter)
        else:
            qs = qs.filter(user=self.request.user)

        name = self.request.query_params.get("name")
        if name:
            qs = qs.filter(name__icontains=name)

        quantity = self.request.query_params.get("quantity")
        if quantity not in (None, ""):
            qs = qs.filter(quantity=quantity)

        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category=category)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("quantity"),
            max=Max("quantity"),
            min=Min("quantity"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(detail=False, methods=["GET"], url_path="export")
    def export_excel(self, request, *args, **kwargs):
        wb = Workbook()
        ws = wb.active
        ws.title = "Товары"

        ws.append(["ID", "Название", "Количество", "Категория", "Пользователь"])

        products = self.get_queryset().select_related("category", "user")
        for p in products:
            ws.append([
                p.id,
                p.name,
                p.quantity,
                p.category.name if p.category else "",
                p.user.username if p.user else "",
            ])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = 'attachment; filename="products.xlsx"'
        wb.save(response)
        return response


class ProductTypesViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = ProductType.objects.all()
    serializer_class = ProductTypeSerializer
    permission_classes = [IsAuthenticated, TOTPRequiredForEdit]

    def get_queryset(self):
        qs = super().get_queryset()

        name = self.request.query_params.get("name")
        if name:
            qs = qs.filter(name__icontains=name)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class CustomersViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, TOTPRequiredForEdit]

    def get_queryset(self):
        qs = super().get_queryset()

        first_name = self.request.query_params.get("first_name")
        if first_name:
            qs = qs.filter(first_name__icontains=first_name)

        last_name = self.request.query_params.get("last_name")
        if last_name:
            qs = qs.filter(last_name__icontains=last_name)

        phone = self.request.query_params.get("phone")
        if phone:
            qs = qs.filter(phone__icontains=phone)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class OrdersViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, TOTPRequiredForEdit]

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_superuser:
            qs = qs.filter(
                Q(user=self.request.user) | Q(orderitem__product__user=self.request.user)
            ).distinct()

        address = self.request.query_params.get("address")
        if address:
            qs = qs.filter(address__icontains=address)

        customer = self.request.query_params.get("customer")
        if customer:
            qs = qs.filter(customer=customer)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class OrderItemsViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated, TOTPRequiredForEdit]

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_superuser:
            qs = qs.filter(
                Q(product__user=self.request.user) | Q(order__user=self.request.user)
            ).distinct()

        order = self.request.query_params.get("order")
        if order:
            qs = qs.filter(order=order)

        product = self.request.query_params.get("product")
        if product:
            qs = qs.filter(product=product)

        count = self.request.query_params.get("count")
        if count not in (None, ""):
            qs = qs.filter(count=count)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("*"),
            avg=Avg("count"),
            max=Max("count"),
            min=Min("count"),
        )
        stats["count"] = stats["total"]
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ProductImagesViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    permission_classes = [IsAuthenticated, TOTPRequiredForEdit]


class UsersViewset(
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_superuser:
            return super().get_queryset()
        return User.objects.none()


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="me", methods=["GET"])
    def get_me(self, request, *args, **kwargs):
        data = {
            "is_authenticated": self.request.user.is_authenticated,
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "is_superuser": self.request.user.is_superuser,
                "role": self.request.user.profile.role if hasattr(self.request.user, "profile") else None,
            })

        return Response(data=data)

    @action(detail=False, url_path="logout", methods=["POST"])
    def logout(self, *args, **kwargs):
        django_logout(self.request)
        return Response()

    @action(detail=False, url_path="login", methods=["POST"])
    def login(self, *args, **kwargs):
        username = self.request.data.get("username")
        password = self.request.data.get("password")

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            "success": success
        }, status=status_code)


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    class OTPSerializer(serializers.Serializer):
        key = serializers.CharField()

    @action(detail=False, url_path="me", methods=["GET"])
    def get_me(self, request, *args, **kwargs):
        data = {
            "is_authenticated": self.request.user.is_authenticated,
        }

        if self.request.user.is_authenticated:
            activated = self.request.session.get("totp_activated", False)
            timeout = self.request.session.get("totp_timeout", 0)
            remaining = max(0, int(timeout - time.time())) if activated else 0
            if remaining == 0:
                activated = False

            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "is_superuser": self.request.user.is_superuser,
                "role": self.request.user.profile.role if hasattr(self.request.user, "profile") else None,
                "totp_activated": activated,
                "totp_remaining": remaining,
            })

        return Response(data=data)

    @action(detail=False, url_path="logout", methods=["POST"])
    def logout(self, *args, **kwargs):
        django_logout(self.request)
        return Response()

    @action(detail=False, url_path="login", methods=["POST"])
    def login(self, *args, **kwargs):
        username = self.request.data.get("username")
        password = self.request.data.get("password")

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            "success": success
        }, status=status_code)

    @action(detail=False, url_path="refresh-totp", methods=["POST"], permission_classes=[IsAuthenticated])
    def refresh_totp(self, request, *args, **kwargs):
        secret = pyotp.random_base32()
        profile, _ = Profile.objects.get_or_create(user=request.user)
        profile.otp_key = secret
        profile.save()

        request.session["totp_activated"] = False
        request.session["totp_timeout"] = 0

        totp = pyotp.TOTP(secret)
        url = totp.provisioning_uri(
            name=request.user.username,
            issuer_name="Маркетплейс",
        )
        return Response({"url": url})

    @action(detail=False, url_path="validate-totp", methods=["POST"], permission_classes=[IsAuthenticated])
    def validate_totp(self, request, *args, **kwargs):
        serializer = self.OTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        profile, _ = Profile.objects.get_or_create(user=request.user)
        if not profile.otp_key:
            return Response({"status": "restricted", "detail": "Сначала сгенерируйте QR-код"}, status=403)

        key = serializer.validated_data["key"].replace(" ", "")
        totp = pyotp.TOTP(profile.otp_key)

        if totp.verify(key, valid_window=1): 
            request.session["totp_activated"] = True
            request.session["totp_timeout"] = time.time() + TOTP_LIFETIME_SECONDS
            return Response({
                "status": "ok",
                "expires_in": TOTP_LIFETIME_SECONDS,
            })

        request.session["totp_activated"] = False
        return Response({"status": "restricted"}, status=403)