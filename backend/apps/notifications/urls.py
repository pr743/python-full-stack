
from rest_framework.routers import DefaultRouter # type: ignore
from .views import NotificationViewSet


router = DefaultRouter()

router.register(
    "notifications",
    NotificationViewSet,
    basename="notification"
)

urlpatterns = router.urls
