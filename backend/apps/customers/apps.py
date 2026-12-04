from django.apps import AppConfig # type: ignore


class CustomersConfig(AppConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"
    name = "apps.customers"