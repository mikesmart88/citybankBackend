from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter


geolocator = Nominatim(
    user_agent="dropickup_shipment_tracker"
)

geocode = RateLimiter(
    geolocator.geocode,
    min_delay_seconds=1,
    swallow_exceptions=False
)




def get_coordinates(address, city, country):
    if not city or not country:
        raise ValueError("City and country are required.")

    queries = []

    if address:
        queries.append(f"{address}, {city}, {country}")
        queries.append(f"{address}, {country}")

    queries.append(f"{city}, {country}")

    for query in queries:
        location = geocode(query)

        if location:
            return {
                "latitude": location.latitude,
                "longitude": location.longitude,
                "address": location.address,
            }

    raise ValueError(
        f"Could not find the location using these searches: {queries}"
    )


import math
from geopy.distance import geodesic


def generate_route_points(
    origin_lat,
    origin_lng,
    destination_lat,
    destination_lng,
    number_of_points=40
):
    start = (float(origin_lat), float(origin_lng))
    end = (float(destination_lat), float(destination_lng))

    lat1, lon1 = map(math.radians, start)
    lat2, lon2 = map(math.radians, end)

    delta_lon = lon2 - lon1

    bearing = math.atan2(
        math.sin(delta_lon) * math.cos(lat2),
        math.cos(lat1) * math.sin(lat2)
        - math.sin(lat1) * math.cos(lat2) * math.cos(delta_lon)
    )

    bearing = math.degrees(bearing)

    total_distance = geodesic(start, end).kilometers

    points = []

    for i in range(number_of_points + 1):
        fraction = i / number_of_points

        point = geodesic(
            kilometers=total_distance * fraction
        ).destination(start, bearing)

        points.append({
            "latitude": point.latitude,
            "longitude": point.longitude,
        })

    return points

def generate_route_points(
    start_latitude,
    start_longitude,
    end_latitude,
    end_longitude,
    number_of_points=41
):
    """
    Generate geographical coordinates along a great-circle route.
    Includes both origin and destination.
    """

    start_latitude = math.radians(float(start_latitude))
    start_longitude = math.radians(float(start_longitude))

    end_latitude = math.radians(float(end_latitude))
    end_longitude = math.radians(float(end_longitude))

    def to_vector(lat, lon):
        return (
            math.cos(lat) * math.cos(lon),
            math.cos(lat) * math.sin(lon),
            math.sin(lat)
        )

    start = to_vector(start_latitude, start_longitude)
    end = to_vector(end_latitude, end_longitude)

    dot = sum(a * b for a, b in zip(start, end))
    dot = max(-1.0, min(1.0, dot))

    angle = math.acos(dot)

    route = []

    for i in range(number_of_points):

        fraction = i / (number_of_points - 1)

        if angle < 1e-10:
            vector = start

        else:
            sin_angle = math.sin(angle)

            if abs(sin_angle) < 1e-10:
                raise ValueError(
                    "Cannot interpolate this nearly antipodal route."
                )

            a = math.sin((1 - fraction) * angle) / sin_angle
            b = math.sin(fraction * angle) / sin_angle

            vector = tuple(
                a * x + b * y
                for x, y in zip(start, end)
            )

        x, y, z = vector

        latitude = math.degrees(
            math.atan2(z, math.sqrt(x*x + y*y))
        )

        longitude = math.degrees(
            math.atan2(y, x)
        )

        route.append({
            "latitude": round(latitude, 7),
            "longitude": round(longitude, 7)
        })

    return route



from decimal import Decimal
from django.utils import timezone


def initialize_simulation(shipment, duration_minutes=60, movement_interval=60):
    """
    Generate and initialize a shipment movement simulation.
    """

    from .models import ShipmentSimulation

    if not shipment.origin_latitude or not shipment.origin_longitude:
        raise ValueError("Shipment origin coordinates are missing.")

    if not shipment.destination_latitude or not shipment.destination_longitude:
        raise ValueError("Shipment destination coordinates are missing.")

    simulation, created = ShipmentSimulation.objects.get_or_create(
        shipment=shipment
    )

    if simulation.is_active:
        raise ValueError("Cannot reinitialize an active simulation.")

    route = generate_route_points(
        shipment.origin_latitude,
        shipment.origin_longitude,
        shipment.destination_latitude,
        shipment.destination_longitude,
        number_of_points=41
    )

    simulation.route_points = route

    simulation.current_step = 0
    simulation.current_checkpoint = 0

    simulation.current_latitude = Decimal(
        str(route[0]["latitude"])
    )

    simulation.current_longitude = Decimal(
        str(route[0]["longitude"])
    )

    simulation.duration_minutes = duration_minutes
    simulation.movement_interval = movement_interval

    simulation.started_at = None
    simulation.last_movement = timezone.now()
    simulation.is_active = False

    simulation.save()

    return simulation


def start_simulation(shipment):
    """
    Activate a prepared shipment simulation.
    """

    from .models import ShipmentSimulation

    from django.utils import timezone

    simulation = ShipmentSimulation.objects.get(shipment=shipment)

    if not simulation.route_points or len(simulation.route_points) < 2:
        raise ValueError("Shipment route has not been initialized.")

    if simulation.is_active:
        return simulation

    if simulation.current_step >= len(simulation.route_points) - 1:
        raise ValueError("This shipment has already completed its route.")

    now = timezone.now()

    simulation.started_at = now
    simulation.last_movement = now
    simulation.is_active = True

    shipment.status = "in_transit"
    shipment.save(update_fields=["status", "updated_at"])

    simulation.save()

    return simulation



def advance_simulation(shipment_id):
    """
    Calculate and save the current package position
    using elapsed simulation time.
    """

    import math

    from decimal import Decimal
    from django.db import transaction
    from django.utils import timezone

    from .models import ShipmentSimulation, Shipment

    with transaction.atomic():

        simulation = (
            ShipmentSimulation.objects
            .select_for_update()
            .select_related("shipment")
            .get(shipment_id=shipment_id)
        )

        shipment = simulation.shipment

        if not simulation.is_active:
            return simulation

        if not simulation.started_at:
            return simulation

        route = simulation.route_points

        if len(route) < 2:
            raise ValueError("Invalid shipment route.")

        now = timezone.now()

        total_seconds = simulation.duration_minutes * 60

        if total_seconds <= 0:
            raise ValueError("Simulation duration must be positive.")

        elapsed = max(
            0,
            (now - simulation.started_at).total_seconds()
        )

        progress = min(elapsed / total_seconds, 1.0)

        # Calculate continuous position between route points
        route_position = progress * (len(route) - 1)

        lower_index = min(
            math.floor(route_position),
            len(route) - 2
        )

        upper_index = lower_index + 1

        fraction = route_position - lower_index

        start = route[lower_index]
        end = route[upper_index]

        latitude = (
            float(start["latitude"]) +
            (float(end["latitude"]) - float(start["latitude"]))
            * fraction
        )

        longitude = (
            float(start["longitude"]) +
            (float(end["longitude"]) - float(start["longitude"]))
            * fraction
        )

        # Complete the journey
        if progress >= 1.0:
            latitude = float(route[-1]["latitude"])
            longitude = float(route[-1]["longitude"])

            simulation.current_step = len(route) - 1
            simulation.is_active = False

            shipment.status = "delivered"

            shipment.save(
                update_fields=["status", "updated_at"]
            )

        else:
            simulation.current_step = lower_index

        simulation.current_latitude = Decimal(
            str(round(latitude, 7))
        )

        simulation.current_longitude = Decimal(
            str(round(longitude, 7))
        )

        update_checkpoint_progress(
            simulation,
            route_position,
            now
        )

        simulation.last_movement = now

        simulation.save()

        return simulation


def update_checkpoint_progress(simulation, route_position, now):
    """
    Automatically complete checkpoints when the shipment
    passes their geographical position along its route.
    """

    import math

    from .models import TrackingCheckpoint

    route = simulation.route_points

    checkpoints = (
        TrackingCheckpoint.objects
        .filter(shipment=simulation.shipment)
        .order_by("order")
    )

    latest_checkpoint = simulation.current_checkpoint

    def distance_km(point_a, point_b):
        lat1 = math.radians(float(point_a["latitude"]))
        lon1 = math.radians(float(point_a["longitude"]))

        lat2 = math.radians(float(point_b["latitude"]))
        lon2 = math.radians(float(point_b["longitude"]))

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(lat1) * math.cos(lat2)
            * math.sin(dlon / 2) ** 2
        )

        return 6371 * 2 * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a)
        )

    for checkpoint in checkpoints:

        if checkpoint.completed:
            latest_checkpoint = max(
                latest_checkpoint,
                checkpoint.order
            )
            continue

        checkpoint_point = {
            "latitude": float(checkpoint.latitude),
            "longitude": float(checkpoint.longitude),
        }

        nearest_index = min(
            range(len(route)),
            key=lambda index: distance_km(
                checkpoint_point,
                route[index]
            )
        )

        nearest_distance = distance_km(
            checkpoint_point,
            route[nearest_index]
        )

        # Ignore checkpoints too far away from the generated route.
        if nearest_distance > 100:
            continue

        # Only complete a checkpoint after passing its route position.
        if route_position >= nearest_index:

            checkpoint.completed = True
            checkpoint.checkpoint_time = now

            checkpoint.save(
                update_fields=["completed", "checkpoint_time"]
            )

            latest_checkpoint = max(
                latest_checkpoint,
                checkpoint.order
            )

    simulation.current_checkpoint = latest_checkpoint
