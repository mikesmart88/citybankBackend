from django.db import models

# Create your models here.
import uuid
import random
import string
import os

from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from decimal import Decimal
from .services import get_coordinates


def generate_tracking_code():
    while True:
        code = "DP" + "".join(
            random.choices(string.ascii_uppercase + string.digits, k=10)
        )

        if not Shipment.objects.filter(tracking_code=code).exists():
            return code


def validate_package_media(file):
    allowed_extensions = [
        ".jpg", ".jpeg", ".png", ".webp",
        ".mp4", ".mov", ".webm", ".avi", ".mkv"
    ]

    extension = os.path.splitext(file.name)[1].lower()

    if extension not in allowed_extensions:
        raise ValidationError("Only image and video files are allowed.")

    max_size = 50 * 1024 * 1024

    if file.size > max_size:
        raise ValidationError("File size cannot exceed 50MB.")

class Shipment(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("picked_up", "Picked Up"),
        ("in_transit", "In Transit"),
        ("at_facility", "At Facility"),
        ("out_for_delivery", "Out for Delivery"),
        ("delivered", "Delivered"),
        ("delayed", "Delayed"),
        ("cancelled", "Cancelled"),
    ]

    tracking_code = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )

    package_name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    package_media = models.FileField(
    upload_to="dropickupapp/packages/",
    blank=True,
    null=True,
    validators=[validate_package_media]
    )

    MEDIA_TYPE_CHOICES = [
        ("image", "Image"),
        ("video", "Video"),
    ]

    media_type = models.CharField(
        max_length=10,
        choices=MEDIA_TYPE_CHOICES,
        default="image"
    )

    # Sender
    sender_name = models.CharField(max_length=255)
    sender_email = models.EmailField(blank=True)
    sender_phone = models.CharField(max_length=30, blank=True)

    # Receiver
    receiver_name = models.CharField(max_length=255)
    receiver_email = models.EmailField(blank=True)
    receiver_phone = models.CharField(max_length=30, blank=True)

    # Origin
    origin_address = models.CharField(max_length=500, null=True, blank=True)
    origin_city = models.CharField(max_length=150)
    origin_country = models.CharField(max_length=150)
    origin_latitude = models.DecimalField(
    max_digits=10,
    decimal_places=7,
    blank=True,
    null=True
)

    origin_longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True
    )
    # Destination
    destination_address = models.CharField(max_length=500, null=True, blank=True)
    destination_city = models.CharField(max_length=150)
    destination_country = models.CharField(max_length=150)
    destination_latitude = models.DecimalField(
    max_digits=10,
    decimal_places=7,
    blank=True,
    null=True
)

    destination_longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="pending"
    )

    estimated_delivery = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    def save(self, *args, **kwargs):
        old = None

        if self.pk:
            old = Shipment.objects.filter(pk=self.pk).first()

        origin_changed = (
            old is None
            or old.origin_address != self.origin_address
            or old.origin_city != self.origin_city
            or old.origin_country != self.origin_country
            or self.origin_latitude is None
            or self.origin_longitude is None
        )

        destination_changed = (
            old is None
            or old.destination_address != self.destination_address
            or old.destination_city != self.destination_city
            or old.destination_country != self.destination_country
            or self.destination_latitude is None
            or self.destination_longitude is None
        )

        if origin_changed:
            origin = get_coordinates(
                self.origin_address,
                self.origin_city,
                self.origin_country
            )

            self.origin_latitude = Decimal(str(origin["latitude"]))
            self.origin_longitude = Decimal(str(origin["longitude"]))

        if destination_changed:
            destination = get_coordinates(
                self.destination_address,
                self.destination_city,
                self.destination_country
            )

            self.destination_latitude = Decimal(str(destination["latitude"]))
            self.destination_longitude = Decimal(str(destination["longitude"]))

        if not self.tracking_code:
            self.tracking_code = generate_tracking_code()

        if self.package_media:
            extension = os.path.splitext(self.package_media.name)[1].lower()

            video_extensions = [
                ".mp4", ".mov", ".webm", ".avi", ".mkv"
            ]

            self.media_type = (
                "video" if extension in video_extensions else "image"
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tracking_code} - {self.package_name}"

    class Meta:
        ordering = ["-created_at"]


class TrackingCheckpoint(models.Model):

    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.CASCADE,
        related_name="checkpoints"
    )

    location_name = models.CharField(max_length=255)
    city = models.CharField(max_length=150, blank=True)
    country = models.CharField(max_length=150, blank=True)

    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)

    status = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    checkpoint_time = models.DateTimeField(default=timezone.now)

    completed = models.BooleanField(default=False)

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "checkpoint_time"]

    def __str__(self):
        return f"{self.shipment.tracking_code} - {self.location_name}"


class ShipmentSimulation(models.Model):

    shipment = models.OneToOneField(
        Shipment,
        on_delete=models.CASCADE,
        related_name="simulation"
    )

    # Current simulated package position
    current_latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True
    )

    current_longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        blank=True,
        null=True
    )

    current_checkpoint = models.PositiveIntegerField(default=0)

    # How frequently the marker advances, in seconds
    movement_interval = models.PositiveIntegerField(default=60)

    last_movement = models.DateTimeField(default=timezone.now)

    is_active = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    route_points = models.JSONField(default=list, blank=True)

    current_step = models.PositiveIntegerField(default=0)

    started_at = models.DateTimeField(
        blank=True,
        null=True
    )

    duration_minutes = models.PositiveIntegerField(default=60)

    def save(self, *args, **kwargs):
        if self.current_latitude is None:
            self.current_latitude = self.shipment.origin_latitude

        if self.current_longitude is None:
            self.current_longitude = self.shipment.origin_longitude

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Simulation - {self.shipment.tracking_code}"