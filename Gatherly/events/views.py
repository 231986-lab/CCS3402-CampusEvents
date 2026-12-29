from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db import transaction, IntegrityError
from django.db.models import Count, ProtectedError
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect
from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import User, Category, Venue, Event, Registration, Tag
from .serializers import (
    CategorySerializer,
    VenueSerializer,
    EventSerializer,
    RegistrationSerializer,
    TagSerializer,
)
from rest_framework.exceptions import PermissionDenied
from django.db.models import Q
from django import forms


class SignupForm(UserCreationForm):
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email already registered.")
        return email


def identity(request):
    user = request.user
    return {
        "username": user.get_username() or None,
        "role": (
            ("admin" if user.is_admin_role else "student")
            if user.is_authenticated
            else None
        ),
        "csrf": get_token(request),
    }


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def session(request):
    return Response(identity(request))


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
@csrf_protect
def sign_in(request):
    form = AuthenticationForm(request, data=request.data)
    if not form.is_valid():
        return Response({"detail": "Invalid username or password."}, status=400)
    login(request, form.get_user())
    return Response(identity(request))


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
@csrf_protect
def signup(request):
    form = SignupForm(request.data)
    if not form.is_valid():
        return Response(form.errors, status=400)
    try:
        form.save()
    except IntegrityError:
        return Response({"detail": "Account already exists."}, status=409)
    return Response({"detail": "Student created. Please sign in."}, status=201)


@api_view(["POST"])
def sign_out(request):
    logout(request)
    return Response(identity(request))


class CatalogAccess(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or request.user.is_admin_role


class Resource(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, CatalogAccess]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def dispatch(self, request, *args, **kwargs):
        if request.method in permissions.SAFE_METHODS:
            return super().dispatch(request, *args, **kwargs)
        # Acquire the SQLite write lock before checking capacity or uniqueness.
        with transaction.atomic():
            return super().dispatch(request, *args, **kwargs)

    def handle_exception(self, exc):
        if isinstance(exc, (ProtectedError, IntegrityError)):
            transaction.set_rollback(True)
            return Response(
                {"detail": "Record is in use or conflicts with another record."},
                status=409,
            )
        return super().handle_exception(exc)


class Categories(Resource):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    search_fields = ["name"]


class Tags(Resource):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    search_fields = ["name"]


class Venues(Resource):
    queryset = Venue.objects.all()
    serializer_class = VenueSerializer
    search_fields = ["name", "location"]


class Events(Resource):
    queryset = Event.objects.prefetch_related("tags").annotate(
        booked=Count(
            "registrations", filter=~Q(registrations__status="CANCELLED"), distinct=True
        )
    )
    serializer_class = EventSerializer
    search_fields = [
        "title",
        "venue__name",
        "category__name",
        "description",
        "tags__name",
    ]

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    def perform_destroy(self, obj):
        if obj.registrations.exists():
            raise ProtectedError("Bookings exist", [obj])
        obj.delete()


def visible(user):
    rows = Registration.objects.select_related("user", "event")
    return rows if user.is_admin_role else rows.filter(user=user)


class Registrations(Resource):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = RegistrationSerializer
    search_fields = ["event__title", "user__username", "status"]

    def get_queryset(self):
        return visible(self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def perform_destroy(self, obj):
        if obj.status == "ATTENDED" and not self.request.user.is_admin_role:
            raise PermissionDenied()
        obj.delete()


@api_view(["GET"])
def summary(request):
    counts = visible(request.user).aggregate(
        **{key: Count("id", filter=Q(status=key)) for key in Registration.Status.values}
    )
    return Response(
        dict(events=Event.objects.count(), venues=Venue.objects.count(), **counts)
    )


def csrf_error(request, reason=""):
    from django.http import JsonResponse

    return JsonResponse({"detail": "Refresh the page and try again."}, status=403)
