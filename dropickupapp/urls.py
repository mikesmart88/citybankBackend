
from django.urls import path
from .views import TrackShipmentView

urlpatterns = [
    path(
        "track/<str:tracking_code>/",
        TrackShipmentView.as_view(),
        name="track-shipment"
    ),
]
