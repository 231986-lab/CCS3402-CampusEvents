from datetime import timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from events.models import User, Venue, Category, Event, Registration, Tag


class Command(BaseCommand):
    help = "Install fictional data and local-only accounts on an empty demo database."

    @transaction.atomic
    def handle(self, **kwargs):
        if User.objects.exists():
            self.stdout.write("Accounts exist. No data was reset.")
            return
        admin = User.objects.create_user(
            "organizer", "organizer@example.org", "Gather!Demo27", role="ADMIN"
        )
        students = [
            User.objects.create_user(n, n + "@example.org", "Gather!Demo27")
            for n in ["student", "amira", "lee", "sam", "nur", "kai", "asha"]
        ]
        base = timezone.localtime().replace(hour=10, minute=0, second=0, microsecond=0)
        for i, (title, desc, kind, room, cap, tag) in enumerate(
            [
                (
                    "Git Workshop",
                    "Collaborate on a repository and review a pull request.",
                    "Workshop",
                    "Dewan FSKTM",
                    30,
                    "Coding",
                ),
                (
                    "Campus Photo Walk",
                    "Practice framing and light around the lake. Bring a phone or camera.",
                    "Arts",
                    "Studio B",
                    16,
                    "Photography",
                ),
                (
                    "Career Conversations",
                    "Meet alumni and ask about their first year in industry.",
                    "Careers",
                    "Seminar Hall",
                    24,
                    "Alumni",
                ),
                (
                    "Repair Café",
                    "Bring a small item and learn basic repair skills.",
                    "Community",
                    "Maker Lab",
                    12,
                    "Sustainability",
                ),
                (
                    "Data Storytelling",
                    "Turn a table of campus data into an accessible chart.",
                    "Workshop",
                    "Lab A",
                    20,
                    "Data",
                ),
                (
                    "Design Critique",
                    "Get feedback on a mobile interface.",
                    "Arts",
                    "Studio B",
                    1,
                    "Design",
                ),
            ]
        ):
            v, _ = Venue.objects.get_or_create(
                name=room, defaults=dict(capacity=40, location="UPM • Faculty precinct")
            )
            c, _ = Category.objects.get_or_create(name=kind)
            start = base + timedelta(days=5 + i, hours=i)
            e = Event.objects.create(
                title=title,
                description=desc,
                category=c,
                venue=v,
                organizer=admin,
                start_time=start,
                end_time=start + timedelta(hours=2),
                capacity=cap,
            )
            e.tags.add(Tag.objects.get_or_create(name=tag)[0])
            for u in students[1 : 7 - i] if i < 5 else []:
                Registration.objects.create(user=u, event=e)
        self.stdout.write(
            "Local demo only. Sign in as organizer or student with Gather!Demo27"
        )
