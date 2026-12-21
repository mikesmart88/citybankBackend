
import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from dropickupapp.models import ShipmentSimulation
from dropickupapp.services import advance_simulation


class Command(BaseCommand):

    help = "Runs the DropPickup shipment movement engine."

    def add_arguments(self, parser):
        parser.add_argument(
            "--interval",
            type=int,
            default=60,
            help="Seconds between movement updates."
        )

    def handle(self, *args, **options):

        interval = max(1, options["interval"])

        self.stdout.write(
            self.style.SUCCESS(
                "DropPickup Movement Engine Started"
            )
        )

        while True:

            try:
                close_old_connections()

                active_simulations = (
                    ShipmentSimulation.objects
                    .filter(is_active=True)
                    .values_list("shipment_id", flat=True)
                )

                shipment_ids = list(active_simulations)

                for shipment_id in shipment_ids:

                    try:
                        simulation = advance_simulation(shipment_id)

                        self.stdout.write(
                            f"Shipment {shipment_id}: "
                            f"{simulation.current_latitude}, "
                            f"{simulation.current_longitude}"
                        )

                        if not simulation.is_active:
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f"Shipment {shipment_id} delivered."
                                )
                            )

                    except Exception as error:
                        self.stderr.write(
                            f"Shipment {shipment_id}: {error}"
                        )

            except Exception as error:
                self.stderr.write(
                    f"Movement engine error: {error}"
                )

            finally:
                close_old_connections()

            time.sleep(interval)
