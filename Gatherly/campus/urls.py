from django.urls import path, include
from django.views.static import serve
from django.conf import settings
from rest_framework.routers import SimpleRouter
from events import views as v

router = SimpleRouter()
for name, controller in [
    ("categories", v.Categories),
    ("venues", v.Venues),
    ("tags", v.Tags),
    ("events", v.Events),
    ("registrations", v.Registrations),
]:
    router.register(name, controller, basename=name)
urlpatterns = [path("api/", include(router.urls))] + [
    path("api/" + name + "/", fn)
    for name, fn in [
        ("session", v.session),
        ("login", v.sign_in),
        ("logout", v.sign_out),
        ("signup", v.signup),
        ("summary", v.summary),
    ]
]
urlpatterns += [
    path(
        f if f != "index.html" else "",
        serve,
        {"path": f, "document_root": settings.BASE_DIR / "web"},
    )
    for f in ("index.html", "app.js", "campus-api.js", "styles.css", "favicon.svg")
]
