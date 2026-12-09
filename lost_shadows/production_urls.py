from django.urls import path
from lost_shadows.urls import urlpatterns as original_patterns
from .production_views import health, music
urlpatterns = [
    path("healthz/", health),
    path("music/<str:track>/", music),
    *original_patterns,
]
