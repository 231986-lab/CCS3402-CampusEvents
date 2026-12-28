from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db import transaction, IntegrityError
from django.db.models import Count, ProtectedError
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect
from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Club, Venue, Event, Registration
from .serializers import (
    ClubSerializer,
    VenueSerializer,
    EventSerializer,
    RegistrationSerializer,
)


def identity(request):
    user = request.user
    return {
        "username": user.get_username() or None,
        "role": (
            ("admin" if user.is_staff else "student") if user.is_authenticated else None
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
    form = UserCreationForm(request.data)
    if not form.is_valid():
        return Response(form.errors, status=400)
    form.save()
    return Response({"detail": "Student created. Please sign in."}, status=201)


@api_view(["POST"])
def sign_out(request):
    logout(request)
    return Response(identity(request))


class CatalogAccess(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or request.user.is_staff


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


class Clubs(Resource):
    queryset = Club.objects.order_by("name")
    serializer_class = ClubSerializer
    search_fields = ["name"]


class Venues(Resource):
    queryset = Venue.objects.order_by("name")
    serializer_class = VenueSerializer
    search_fields = ["name"]


class Events(Resource):
    queryset = Event.objects.annotate(booked=Count("registration")).order_by("starts")
    serializer_class = EventSerializer
    search_fields = ["title", "club__name", "venue__name"]


def visible(user):
    rows = Registration.objects.order_by("id")
    return rows if user.is_staff else rows.filter(student=user)


class Registrations(Resource):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = RegistrationSerializer
    search_fields = ["event__title", "note"]

    def get_queryset(self):
        return visible(self.request.user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


@api_view(["GET"])
def summary(request):
    return Response(
        {
            "clubs": Club.objects.count(),
            "venues": Venue.objects.count(),
            "events": Event.objects.count(),
            "registrations": visible(request.user).count(),
        }
    )


def csrf_error(request, reason=""):
    from django.http import JsonResponse

    return JsonResponse({"detail": "Refresh the session and retry."}, status=403)
