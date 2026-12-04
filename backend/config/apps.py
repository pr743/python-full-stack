from django.contrib.admin.apps import AdminConfig # type: ignore
from django.contrib.auth.apps import AuthConfig # type: ignore
from django.contrib.contenttypes.apps import ContentTypesConfig # type: ignore


class MongoAdminConfig(AdminConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"


class MongoAuthConfig(AuthConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"


class MongoContentTypesConfig(ContentTypesConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"