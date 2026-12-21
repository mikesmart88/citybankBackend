from django.contrib import admin

# Register your models here.

from django.contrib import admin
from .models import Shipment, TrackingCheckpoint, ShipmentSimulation


class TrackingCheckpointInline(admin.TabularInline):
    model = TrackingCheckpoint
    extra = 0
    can_delete = False
    fields = (
        "order",
        "location_name",
        "city",
        "country",
        "status",
        "checkpoint_time",
        "completed",
    )
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


class ShipmentSimulationInline(admin.StackedInline):
    model = ShipmentSimulation
    extra = 0
    max_num = 1
    can_delete = False

    fields = (
        "current_latitude",
        "current_longitude",
        "current_checkpoint",
        "movement_interval",
        "last_movement",
        "is_active",
    )

    readonly_fields = (
        "current_latitude",
        "current_longitude",
        "current_checkpoint",
        "last_movement",
    )

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):

    list_display = (
        "tracking_code",
        "package_name",
        "sender_name",
        "receiver_name",
        "origin_address",
        "origin_city",
        "destination_address",
        "destination_city",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "origin_country",
        "destination_country",
        "created_at",
    )

    search_fields = (
        "tracking_code",
        "package_name",
        "sender_name",
        "receiver_name",
        "sender_email",
        "receiver_email",
    )

    readonly_fields = (
        "tracking_code",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        ("Package Information", {
            "fields": (
                "tracking_code",
                "package_name",
                "description",
                "package_media",
                "media_type",
            )
        }),

        ("Sender Information", {
            "fields": (
                "sender_name",
                "sender_email",
                "sender_phone",
            )
        }),

        ("Receiver Information", {
            "fields": (
                "receiver_name",
                "receiver_email",
                "receiver_phone",
            )
        }),

        ("Origin Location", {
            "fields": (
                "origin_address",
                "origin_city",
                "origin_country",
                "origin_latitude",
                "origin_longitude",
            )
        }),

        ("Destination Location", {
            "fields": (
                "destination_address",
                "destination_city",
                "destination_country",
                "destination_latitude",
                "destination_longitude",
            )
        }),

        ("Delivery Information", {
            "fields": (
                "status",
                "estimated_delivery",
            )
        }),

        ("Timestamps", {
            "fields": (
                "created_at",
                "updated_at",
            ),
            "classes": ("collapse",),
        }),
    )

    inlines = [
        TrackingCheckpointInline,
        ShipmentSimulationInline,
    ]


@admin.register(TrackingCheckpoint)
class TrackingCheckpointAdmin(admin.ModelAdmin):
    list_display = (
        "shipment",
        "location_name",
        "city",
        "country",
        "status",
        "completed",
        "order",
    )
    list_filter = ("completed", "country")
    search_fields = ("shipment__tracking_code", "location_name", "city")


@admin.register(ShipmentSimulation)
class ShipmentSimulationAdmin(admin.ModelAdmin):
    list_display = (
        "shipment",
        "movement_interval",
        "is_active",
        "last_movement",
    )
    list_filter = ("is_active",)
    search_fields = ("shipment__tracking_code",)
