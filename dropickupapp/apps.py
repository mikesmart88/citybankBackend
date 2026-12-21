from django.apps import AppConfig


class DropickupappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dropickupapp'

    def ready(self):
        from . import signals
