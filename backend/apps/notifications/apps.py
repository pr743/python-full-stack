
from django.apps import AppConfig  # type: ignore


class NotificationsConfig(AppConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"
    name = "apps.notifications"

    def ready(self):
        import apps.notifications.signals  # type: ignore # noqa: F401
