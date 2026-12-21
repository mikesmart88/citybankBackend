
from rest_framework import serializers
from .models import Shipment, TrackingCheckpoint, ShipmentSimulation


class TrackingCheckpointSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrackingCheckpoint
        fields = [
            "location_name",
            "city",
            "country",
            "latitude",
            "longitude",
            "status",
            "description",
            "checkpoint_time",
            "completed",
            "order",
        ]


class ShipmentSimulationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShipmentSimulation
        fields = [
            "current_latitude",
            "current_longitude",
            "current_checkpoint",
            "current_step",
            "route_points",
            "movement_interval",
            "duration_minutes",
            "started_at",
            "is_active",
            "last_movement",
        ]

class ShipmentTrackingSerializer(serializers.ModelSerializer):
    checkpoints = TrackingCheckpointSerializer(many=True, read_only=True)
    simulation = serializers.SerializerMethodField()
    package_media = serializers.SerializerMethodField()

    class Meta:
        model = Shipment
        fields = [
            "tracking_code",
            "package_name",
            "description",
            "package_media",
            "media_type",

            "sender_name",
            "receiver_name",

            "origin_city",
            "origin_country",
            "origin_latitude",
            "origin_longitude",

            "destination_city",
            "destination_country",
            "destination_latitude",
            "destination_longitude",

            "status",
            "estimated_delivery",
            "created_at",
            "updated_at",

            "checkpoints",
            "simulation",

            "origin_address",
            "destination_address",
        ]

    def get_package_media(self, obj):
        request = self.context.get("request")

        if not obj.package_media:
            return None

        url = obj.package_media.url

        return request.build_absolute_uri(url) if request else url

    def get_simulation(self, obj):
        simulation = getattr(obj, "simulation", None)

        if not simulation:
            return None

        return ShipmentSimulationSerializer(simulation).data
