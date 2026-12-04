
from django.db import models # type: ignore
from django.conf import settings # type: ignore

from apps.customers.models import Customer


class Complaint(models.Model):

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        CRITICAL = "CRITICAL", "Critical"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="complaints"
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    category = models.CharField(max_length=100)

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN
    )

    assigned_to = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_complaints"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ComplaintNote(models.Model):

    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name="notes"
    )

    staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="complaint_notes"
    )

    note = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Note for {self.complaint.title} by {self.staff.username}"





class ComplaintActivity(models.Model):

    class ActivityType(models.TextChoices):
        CREATED = "CREATED", "Complaint Created"
        ASSIGNED = "ASSIGNED", "Complaint Assigned"
        STATUS_CHANGED = "STATUS_CHANGED", "Status Changed"
        NOTE_ADDED = "NOTE_ADDED", "Note Added"

    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name="activities"
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="complaint_activities"
    )

    activity_type = models.CharField(
        max_length=20,
        choices=ActivityType.choices
    )

    description = models.TextField()

    old_value = models.CharField(
        max_length=100,
        blank=True,
        default=""
    )

    new_value = models.CharField(
        max_length=100,
        blank=True,
        default=""
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @classmethod
    def record_status_change(cls, complaint, old_status, new_status, actor=None):
        return cls.objects.create(
            complaint=complaint,
            actor=actor,
            activity_type=cls.ActivityType.STATUS_CHANGED,
            description=(
                f"Complaint status changed from "
                f"{old_status} to {new_status}."
            ),
            old_value=old_status,
            new_value=new_status,
        )

    def __str__(self):
        return (
            f"{self.activity_type} - "
            f"{self.complaint.title}"
        )
