from rest_framework.routers import DefaultRouter # type: ignore
from .views import ComplaintViewSet, ComplaintNoteViewSet,ComplaintActivityViewSet

router = DefaultRouter()

router.register("complaints", ComplaintViewSet, basename="complaint")
router.register("complaint-notes", ComplaintNoteViewSet, basename="complaint-note")
router.register(
    "complaint-activities",
    ComplaintActivityViewSet,
    basename="complaint-activity"
)

urlpatterns = router.urls
