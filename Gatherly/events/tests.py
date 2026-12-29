from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from .models import User, Venue, Category, Tag, Event, Registration


class Integration(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.a = User.objects.create_user("alice", "alice@example.org", "BookWeek!248")
        cls.b = User.objects.create_user("bob", "b@example.org")
        cls.staff = User.objects.create_user("owner", "o@example.org", role="ADMIN")
        cls.v = Venue.objects.create(name="Hall", location="Campus", capacity=40)
        cls.cat = Category.objects.create(name="Lab")
        cls.t = timezone.now() + timedelta(days=4)
        cls.e = Event.objects.create(
            title="Git",
            description="Workshop",
            venue=cls.v,
            category=cls.cat,
            organizer=cls.staff,
            capacity=1,
            start_time=cls.t,
            end_time=cls.t + timedelta(hours=1),
        )

    def setUp(self):
        self.c = APIClient(enforce_csrf_checks=True)
        self.use(self.a)

    def token(self):
        self.c.credentials(HTTP_X_CSRFTOKEN=self.c.get("/api/session/").json()["csrf"])

    def use(self, u):
        self.c.force_login(u)
        self.token()

    def req(self, path, method="get", data=None, expected=200):
        r = getattr(self.c, method)("/api/" + path + "/", data, format="json")
        self.assertEqual(r.status_code, expected, r.content)
        if r.content:
            return r.json()

    def book(self, code=201):
        return self.req("registrations", "post", {"event": self.e.pk}, code)

    def test_01_anonymous(self):
        self.c.logout()
        self.req("events", expected=403)

    def test_02_bad_password(self):
        self.c.logout()
        self.token()
        self.req("login", "post", dict(username="alice", password="invalid"), 400)

    def test_03_session(self):
        self.c.logout()
        self.token()
        self.assertEqual(
            self.req("login", "post", dict(username="alice", password="BookWeek!248"))[
                "role"
            ],
            "student",
        )
        self.token()
        self.req("logout", "post", {})
        self.req("summary", expected=403)

    def test_04_signup(self):
        self.c.logout()
        self.token()
        p = "CampusWeek!248"
        self.req(
            "signup",
            "post",
            dict(
                username="dan",
                email="d@example.org",
                password1=p,
                password2=p,
                role="ADMIN",
            ),
            201,
        )
        u = User.objects.get(username="dan")
        self.assertFalse(u.is_admin_role)
        self.assertNotEqual(u.password, p)
        self.assertTrue(u.check_password(p))

    def test_05_csrf(self):
        self.c.credentials()
        self.book(403)

    def test_06_owner(self):
        key = "registrations/" + str(self.book()["id"])
        self.use(self.b)
        for m in ["get", "patch", "delete"]:
            self.req(key, m, {}, 404)
        self.assertEqual(self.req("summary")["CONFIRMED"], 0)

    def test_07_forged_user(self):
        self.req("registrations", "post", dict(event=self.e.pk, user=self.b.pk), 400)

    def test_08_role(self):
        for k in ["events", "venues", "tags", "categories"]:
            self.req(k, "post", {}, 403)

    def test_09_duplicate(self):
        self.book()
        self.book(400)
        self.assertEqual(Registration.objects.count(), 1)

    def test_10_last_place(self):
        self.book()
        self.use(self.b)
        self.book(400)

    def test_11_reopen(self):
        key = "registrations/" + str(self.book()["id"])
        self.req(key, "patch", dict(status="CANCELLED"))
        self.assertEqual(self.req("events")[0]["booked"], 0)
        self.use(self.b)
        self.book()
        self.use(self.a)
        self.req(key, "patch", dict(status="CONFIRMED"), 400)

    def test_12_booking_crud(self):
        key = "registrations/" + str(self.book()["id"])
        self.req(key)
        self.req(key, "patch", dict(status="CANCELLED"))
        self.req(key, "patch", dict(status="CONFIRMED"))
        self.req(key, "delete", expected=204)
        self.assertEqual(self.req("events")[0]["booked"], 0)

    def cycle(self, name, data, patch):
        self.use(self.staff)
        key = name + "/" + str(self.req(name, "post", data, 201)["id"])
        self.req(key, "patch", patch)
        got = self.req(key)
        for k, v in patch.items():
            self.assertEqual(got[k], v)
        self.req(key, "delete", expected=204)
        self.req(key, expected=404)

    def test_13_venue_crud(self):
        self.cycle(
            "venues",
            dict(name="Room", location="Block A", capacity=10),
            dict(capacity=8),
        )

    def test_14_category_crud(self):
        self.cycle("categories", dict(name="Talk"), dict(name="Panel"))

    def test_15_tag_crud(self):
        self.cycle("tags", dict(name="Data"), dict(name="Design"))

    def payload(self, days=1):
        t = self.t + timedelta(days=days)
        return dict(
            title="Talk",
            description="Demo",
            venue=self.v.pk,
            category=self.cat.pk,
            capacity=20,
            start_time=t.isoformat(),
            end_time=(t + timedelta(hours=1)).isoformat(),
        )

    def test_16_event_crud(self):
        self.cycle("events", self.payload(), dict(title="Panel"))

    def test_17_overlap(self):
        self.use(self.staff)
        self.req("events", "post", self.payload(0), 400)

    def test_18_limits(self):
        self.use(self.staff)
        for n in [0, 41]:
            self.req("events", "post", dict(self.payload(), capacity=n), 400)

    def test_19_protected(self):
        self.book()
        self.use(self.staff)
        for k in ["venues/" + str(self.v.pk), "events/" + str(self.e.pk)]:
            self.req(k, "delete", expected=409)

    def test_20_search(self):
        self.assertEqual(len(self.req("events", data={"search": "Hall"})), 1)
        self.assertEqual(self.req("events", data={"search": "O'Brien"}), [])

    def test_21_attendance(self):
        key = "registrations/" + str(self.book()["id"])
        self.req(key, "patch", dict(status="ATTENDED"), 400)
        self.use(self.staff)
        self.req(key, "patch", dict(status="ATTENDED"), 400)
        Event.objects.update(start_time=timezone.now() - timedelta(hours=1))
        self.req(key, "patch", dict(status="ATTENDED"))
        self.assertEqual(self.req("events")[0]["booked"], 1)

    def test_22_closed(self):
        Event.objects.update(start_time=timezone.now())
        self.book(400)

    def test_23_fetch(self):
        for n in range(4):
            Event.objects.create(
                title="Session",
                description="Demo",
                venue=self.v,
                category=self.cat,
                organizer=self.staff,
                capacity=1,
                start_time=self.t + timedelta(days=n + 1),
                end_time=self.t + timedelta(days=n + 1, hours=1),
            )
        from .views import Events
        from .serializers import EventSerializer

        with self.assertNumQueries(2):
            self.assertEqual(
                len(EventSerializer(Events.queryset.all(), many=True).data), 5
            )

    def test_24_invalid_end(self):
        self.use(self.staff)
        d = self.payload()
        d["end_time"] = d["start_time"]
        self.req("events", "post", d, 400)
