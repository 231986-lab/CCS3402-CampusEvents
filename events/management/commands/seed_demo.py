from datetime import timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from events.models import Club, Venue, Event


class Command(BaseCommand):
    help = "Create sample campus events without creating accounts."

    @transaction.atomic
    def handle(self, **options):
        for days, (club_name, room, title, capacity) in enumerate([
            ("Computing Club", "Lab A", "Python Workshop", 1),
            ("Photography Club", "Studio B", "Campus Photo Walk", 20),
            ("Computing Club", "Lab A", "Database Clinic", 12),
        ], start=5):
            club, _ = Club.objects.get_or_create(name=club_name)
            venue, _ = Venue.objects.get_or_create(name=room)
            start = timezone.localtime().replace(hour=15, minute=0, second=0,
                                                 microsecond=0) + timedelta(days=days)
            event = Event.objects.filter(club=club, venue=venue, title=title,
                                         starts__gt=timezone.now()).first()
            if not event:
                while Event.objects.filter(venue=venue, starts=start).exists():
                    start += timedelta(hours=1)
                event = Event.objects.create(club=club, venue=venue, title=title,
                                             starts=start, capacity=capacity)
            self.stdout.write(f"Event {event.pk}: {title} | {event.capacity} seat(s)")
