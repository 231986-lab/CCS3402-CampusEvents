from django.contrib.auth.models import AbstractUser, UserManager
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class AdminAwareUserManager(UserManager):
    def create_superuser(self, *args, **extra):
        extra.setdefault("role", User.Role.ADMIN)
        return super().create_superuser(*args, **extra)


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Administrator"
        STUDENT = "STUDENT", "Student"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    objects = AdminAwareUserManager()

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Venue(models.Model):
    name = models.CharField(max_length=80, unique=True)
    location = models.CharField(max_length=120)
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=30, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()
    # PROTECT: a category or venue that is in use cannot be deleted
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="events"
    )
    venue = models.ForeignKey(Venue, on_delete=models.PROTECT, related_name="events")
    organizer = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="organized_events"
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="events")
    attendees = models.ManyToManyField(
        User, through="Registration", related_name="joined_events"
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return self.title

    def clean(self):
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                raise ValidationError("End time must be after start time.")
            if self.venue_id:
                clash = Event.objects.filter(
                    venue_id=self.venue_id,
                    start_time__lt=self.end_time,
                    end_time__gt=self.start_time,
                ).exclude(pk=self.pk)
                if clash.exists():
                    raise ValidationError("This venue is already booked for that time.")
        if self.venue_id and self.capacity and self.capacity > self.venue.capacity:
            raise ValidationError("Capacity exceeds the venue capacity.")
        if self.pk and self.capacity:
            active = self.registrations.exclude(
                status=Registration.Status.CANCELLED
            ).count()
            if self.capacity < active:
                raise ValidationError(
                    "Capacity is below the number already registered."
                )

    def seats_left(self):
        taken = self.registrations.exclude(status=Registration.Status.CANCELLED).count()
        return max(self.capacity - taken, 0)


class Registration(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"
        ATTENDED = "ATTENDED", "Attended"

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="registrations"
    )
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="registrations"
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.CONFIRMED
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-registered_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "event"], name="unique_user_event")
        ]

    def __str__(self):
        return f"{self.user} - {self.event}"
