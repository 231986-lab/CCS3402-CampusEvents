from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Club(models.Model):
    name = models.CharField(max_length=100, unique=True)


class Venue(models.Model):
    name = models.CharField(max_length=100, unique=True)


class Event(models.Model):
    title = models.CharField(max_length=120)
    club = models.ForeignKey(Club, on_delete=models.PROTECT)
    venue = models.ForeignKey(Venue, on_delete=models.PROTECT)
    starts = models.DateTimeField()
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    attendees = models.ManyToManyField(User, through="Registration")

    class Meta:
        unique_together = [("venue", "starts")]


class Registration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.PROTECT)
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = [("event", "student")]
