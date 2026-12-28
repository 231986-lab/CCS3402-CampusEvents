from django.urls import path, include
from django.views.generic import TemplateView
from rest_framework.routers import SimpleRouter
from events import views

router = SimpleRouter()
router.register("clubs", views.Clubs)
router.register("venues", views.Venues)
router.register("events", views.Events)
router.register("registrations", views.Registrations, basename="registration")
urlpatterns = [
    path("campus-api.js", TemplateView.as_view(template_name="campus-api.js", content_type="text/javascript")),
    path("", TemplateView.as_view(template_name="console.html")),
    path("api/", include(router.urls)),
    path("api/session/", views.session),
    path("api/signup/", views.signup),
    path("api/login/", views.sign_in),
    path("api/logout/", views.sign_out),
    path("api/summary/", views.summary),
]
