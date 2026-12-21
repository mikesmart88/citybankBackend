from django.db.models.signals import post_save
from django.dispatch import receiver
from .services import generate_route_points, start_simulation

from .models import (
    Shipment,
    TrackingCheckpoint,
    ShipmentSimulation,
)


@receiver(post_save, sender=Shipment)
def create_shipment_tracking(sender, instance, created, **kwargs):

    if not created:
        return

    # Create the origin checkpoint
    TrackingCheckpoint.objects.create(
        shipment=instance,
        location_name=instance.origin_address or f"{instance.origin_city}, {instance.origin_country}",
        city=instance.origin_city,
        country=instance.origin_country,
        latitude=instance.origin_latitude,
        longitude=instance.origin_longitude,
        status="Shipment received",
        description="Your package has been registered.",
        completed=True,
        order=1,
    )

    # Create the destination checkpoint
    TrackingCheckpoint.objects.create(
        shipment=instance,
        location_name=instance.destination_address or f"{instance.destination_city}, {instance.destination_country}",
        city=instance.destination_city,
        country=instance.destination_country,
        latitude=instance.destination_latitude,
        longitude=instance.destination_longitude,
        status="Destination",
        description="This is the expected delivery destination.",
        completed=False,
        order=2,
    )

    # Create the shipment simulation
    route_points = generate_route_points(
        instance.origin_latitude,
        instance.origin_longitude,
        instance.destination_latitude,
        instance.destination_longitude,
    )

    ShipmentSimulation.objects.get_or_create(
        shipment=instance,
        defaults={
            "current_latitude": instance.origin_latitude,
            "current_longitude": instance.origin_longitude,
            "current_checkpoint": 0,
            "current_step": 0,
            "route_points": route_points,
            "movement_interval": 60,
            "duration_minutes": 60,
            "is_active": False,
        }
    )

    start_simulation(instance)