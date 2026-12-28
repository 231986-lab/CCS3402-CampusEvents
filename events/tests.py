from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Club, Venue, Event, Registration


class Backend(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user("leader", is_staff=True)
        cls.a = User.objects.create_user("alice")
        cls.b = User.objects.create_user("bob")
        cls.club = Club.objects.create(name="CS")
        cls.venue = Venue.objects.create(name="Hall")
        cls.event = Event.objects.create(
            title="Lab",
            venue=cls.venue,
            club=cls.club,
            starts=timezone.now() + timedelta(days=1),
            capacity=1,
        )

    def setUp(self):
        self.c = APIClient(enforce_csrf_checks=True)
        self.use(self.a)

    def use(self, user):
        self.c.force_login(user)
        self.token()

    def token(self):
        self.c.credentials(HTTP_X_CSRFTOKEN=self.c.get("/api/session/").json()["csrf"])

    def call(self, method, path, data, code):
        r = getattr(self.c, method)("/api/" + path + "/", data, format="json")
        self.assertEqual(r.status_code, code, r.content)
        return r.json() if r.content else None

    def book(self):
        return self.call("post", "registrations", {"event": self.event.pk}, 201)["id"]

    def test_anonymous(self):
        self.c.logout()
        self.call("get", "events", {}, 403)

    def test_login_cycle(self):
        self.c.logout()
        self.token()
        p = "Tulip#0239-Tree"
        self.call(
            "post",
            "signup",
            dict(username="alex", password1=p, password2=p, is_staff=True),
            201,
        )
        result = self.call("post", "login", dict(username="alex", password=p), 200)
        self.assertEqual(result["role"], "student")
        self.token()
        self.call("post", "logout", {}, 200)
        self.call("get", "summary", {}, 403)

    def test_csrf(self):
        self.c.credentials()
        self.call("post", "registrations", {"event": 1}, 403)

    def test_login_csrf(self):
        self.c.logout()
        self.c.credentials()
        self.call("post", "login", {}, 403)

    def test_catalog_permission(self):
        self.call("post", "clubs", {"name": "X"}, 403)

    def test_owner(self):
        key = self.book()
        self.use(self.b)
        for method in ["get", "delete", "patch"]:
            self.call(method, "registrations/" + str(key), {}, 404)
        self.assertEqual(self.call("get", "summary", {}, 200)["registrations"], 0)

    def test_duplicate(self):
        self.book()
        self.call("post", "registrations", {"event": self.event.pk}, 400)

    def test_full(self):
        self.book()
        self.use(self.b)
        self.call("post", "registrations", {"event": self.event.pk}, 400)

    def test_forged_student(self):
        self.call(
            "post", "registrations", {"event": self.event.pk, "student": self.b.pk}, 400
        )

    def test_closed(self):
        Event.objects.update(starts=timezone.now())
        self.call("post", "registrations", {"event": self.event.pk}, 400)

    def test_protected(self):
        self.book()
        self.use(self.admin)
        self.call("delete", "events/" + str(self.event.pk), {}, 409)

    def test_search(self):
        self.assertEqual(len(self.call("get", "events", {"search": "Hall"}, 200)), 1)
        self.assertEqual(self.call("get", "events", {"search": "Missing"}, 200), [])

    def test_bad_capacity(self):
        self.use(self.admin)
        self.call("patch", "events/" + str(self.event.pk), {"capacity": 0}, 400)

    def test_registration_crud(self):
        path = "registrations/" + str(self.book())
        self.call("patch", path, {"note": "Hello"}, 200)
        self.assertEqual(self.call("get", path, {}, 200)["note"], "Hello")
        self.call("delete", path, {}, 204)
        self.assertEqual(self.call("get", "events", {}, 200)[0]["booked"], 0)

    def test_catalog_crud(self):
        self.use(self.admin)
        paths = []
        for name in ["clubs", "venues"]:
            row = self.call("post", name, {"name": "New"}, 201)
            path = name + "/" + str(row["id"])
            self.call("patch", path, {"name": "Edited"}, 200)
            self.assertEqual(self.call("get", path, {}, 200)["name"], "Edited")
            paths.append(path)
        data = dict(
            title="Talk",
            club=self.club.pk,
            venue=self.venue.pk,
            starts=(timezone.now() + timedelta(days=5)).isoformat(),
            capacity=20,
        )
        path = "events/" + str(self.call("post", "events", data, 201)["id"])
        self.call("patch", path, {"capacity": 12}, 200)
        self.assertEqual(self.call("get", path, {}, 200)["capacity"], 12)
        for path in paths + [path]:
            self.call("delete", path, {}, 204)
