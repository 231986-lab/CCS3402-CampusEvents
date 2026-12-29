from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework import serializers as s
from .models import Event, Category, Tag, Registration, Venue


class CategorySerializer(s.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]


class TagSerializer(s.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]


class VenueSerializer(s.ModelSerializer):
    class Meta:
        model = Venue
        fields = ["id", "name", "location", "capacity"]

    def validate_capacity(self, n):
        if self.instance and self.instance.events.filter(capacity__gt=n).exists():
            raise s.ValidationError("An existing event needs more seats.")
        return n


class EventSerializer(s.ModelSerializer):
    booked = s.IntegerField(read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "category",
            "venue",
            "tags",
            "organizer",
            "start_time",
            "end_time",
            "capacity",
            "booked",
        ]
        read_only_fields = ["organizer"]

    def validate(self, data):
        if (
            "start_time" in data
            and data["start_time"] <= timezone.now()
            and (not self.instance or data["start_time"] != self.instance.start_time)
        ):
            raise s.ValidationError("Choose a future start time.")
        import copy

        candidate = (
            copy.copy(self.instance)
            if self.instance
            else Event(organizer=self.context["request"].user)
        )
        for k, v in data.items():
            if k != "tags":
                setattr(candidate, k, v)
        try:
            candidate.clean()
        except ValidationError as exc:
            raise s.ValidationError(exc.messages)
        return data


class RegistrationSerializer(s.ModelSerializer):
    username = s.CharField(source="user.username", read_only=True)

    class Meta:
        model = Registration
        fields = ["id", "event", "user", "username", "registered_at", "status"]
        read_only_fields = ["user", "registered_at"]
        validators = []

    def validate(self, data):
        u = self.context["request"].user
        if "user" in self.initial_data:
            raise s.ValidationError("Identity comes from the session.")
        if self.instance:
            if "event" in data and data["event"] != self.instance.event:
                raise s.ValidationError("Bookings cannot be transferred.")
            if not u.is_admin_role and self.instance.status == "ATTENDED":
                raise s.ValidationError("Attendance already recorded.")
            e = self.instance.event
        else:
            e = data["event"]
            if e.registrations.filter(user=u).exists():
                raise s.ValidationError(
                    "Already registered. Reopen a cancelled booking in Registrations."
                )
        status = data.get(
            "status", self.instance.status if self.instance else "CONFIRMED"
        )
        if not self.instance and status != "CONFIRMED":
            raise s.ValidationError("New bookings must be confirmed.")
        if status == "ATTENDED" and (
            not u.is_admin_role or e.start_time > timezone.now()
        ):
            raise s.ValidationError(
                "Only administrators can record attendance after the start."
            )
        if status == "CONFIRMED" and e.start_time <= timezone.now():
            raise s.ValidationError("Registration closed.")
        if (
            status != "CANCELLED"
            and (not self.instance or self.instance.status == "CANCELLED")
            and not e.seats_left()
        ):
            raise s.ValidationError("No seats left.")
        return data
