from rest_framework import viewsets # type: ignore
from rest_framework.permissions import IsAuthenticated # type: ignore
from rest_framework.exceptions import PermissionDenied # type: ignore

from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ModelViewSet):

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self):
        return Notification.objects.filter(
            recipient=self.request.user
        ).order_by("-created_at")

    def perform_update(self, serializer):
        notification = self.get_object()

        # Users can only mark their own notifications as read.
        allowed_fields = {"is_read"}
        submitted_fields = set(self.request.data.keys())

        if not submitted_fields.issubset(allowed_fields):
            raise PermissionDenied(
                "You can only update the read status of a notification."
            )

        serializer.save()
