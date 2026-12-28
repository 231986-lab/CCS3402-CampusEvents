from rest_framework import serializers
from django.utils import timezone
from .models import Club, Venue, Event, Registration


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = ["id", "name"]


class VenueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = ["id", "name"]


class EventSerializer(serializers.ModelSerializer):
    booked = serializers.IntegerField(read_only=True)

    class Meta:
        model = Event
        fields = ["id", "title", "club", "venue", "starts", "capacity", "booked"]

    def validate(self, data):
        if "starts" in data and data["starts"] <= timezone.now():
            raise serializers.ValidationError("Choose a future start time.")
        if (
            self.instance
            and data.get("capacity", self.instance.capacity) < self.instance.booked
        ):
            raise serializers.ValidationError(
                "Capacity cannot be below current attendance."
            )
        return data


class RegistrationSerializer(serializers.ModelSerializer):
    student = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Registration
        fields = ["id", "student", "event", "note"]
        validators = []

    def validate(self, data):
        if "student" in self.initial_data:
            raise serializers.ValidationError("Student is assigned from the session.")
        if self.instance:
            if "event" in data and self.instance.event_id != data["event"].pk:
                raise serializers.ValidationError(
                    "Cancel and register again to change events."
                )
            return data
        event = data["event"]
        if event.starts <= timezone.now():
            raise serializers.ValidationError("Registration closed.")
        if event.registration_set.filter(student=self.context["request"].user).exists():
            raise serializers.ValidationError("Already registered.")
        if event.registration_set.count() >= event.capacity:
            raise serializers.ValidationError("No seats left.")
        return data
