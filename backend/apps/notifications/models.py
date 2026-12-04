from django.db import models # type: ignore
from django.conf import settings # type: ignore
from apps.complaints.models import Complaint


class Notification(models.Model):

    class NotificationType(models.TextChoices):
        CREATED = "CREATED", "Complaint Created"
        ASSIGNED = "ASSIGNED", "Complaint Assigned"
        UPDATED = "UPDATED", "Complaint Updated"
        RESOLVED = "RESOLVED", "Complaint Resolved"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices
    )

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message[:50]