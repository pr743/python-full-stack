
from django.db.models.signals import post_save # type: ignore
from django.dispatch import receiver # type: ignore

from apps.complaints.models import Complaint
from apps.accounts.models import AccountProfile
from .models import Notification


@receiver(post_save, sender=Complaint)
def create_complaint_notification(sender, instance, created, **kwargs):

    # Generate notifications only when a new complaint is created.
    if not created:
        return

    # Find all registered administrators and support staff.
    staff_profiles = AccountProfile.objects.filter(
        role__in=[
            AccountProfile.Role.ADMIN,
            AccountProfile.Role.SUPPORT,
        ]
    ).select_related("user")

    # Create a notification for each staff member.
    for profile in staff_profiles:
        Notification.objects.create(
            recipient=profile.user,
            complaint=instance,
            notification_type=Notification.NotificationType.CREATED,
            message=f"New complaint received: {instance.title}",
        )
