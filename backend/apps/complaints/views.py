
from rest_framework import viewsets  # type: ignore
from rest_framework.exceptions import PermissionDenied, ValidationError  # type: ignore

from .models import Complaint, ComplaintNote, ComplaintActivity
from .serializers import (
    ComplaintSerializer,
    CustomerComplaintSerializer,
    ComplaintNoteSerializer,
    ComplaintActivitySerializer,
)

from apps.accounts.models import AccountProfile
from apps.notifications.models import Notification


class ComplaintViewSet(viewsets.ModelViewSet):

    serializer_class = ComplaintSerializer

    ALLOWED_STATUS_TRANSITIONS = {
        Complaint.Status.OPEN: [
            Complaint.Status.IN_PROGRESS,
        ],
        Complaint.Status.IN_PROGRESS: [
            Complaint.Status.RESOLVED,
        ],
        Complaint.Status.RESOLVED: [
            Complaint.Status.CLOSED,
        ],
        Complaint.Status.CLOSED: [],
    }

    def is_admin(self):
        profile = getattr(self.request.user, "profile", None)

        return bool(
            profile and profile.role == AccountProfile.Role.ADMIN
        )

    def get_serializer_class(self):
        user = self.request.user

        if getattr(user, "customer", None):
            return CustomerComplaintSerializer

        return ComplaintSerializer

    def get_queryset(self):
        user = self.request.user
        profile = getattr(user, "profile", None)

        # Admin can view all complaints.
        if profile and profile.role == AccountProfile.Role.ADMIN:
            return Complaint.objects.all().order_by("-created_at")

        # Support staff can view assigned complaints only.
        if profile and profile.role == AccountProfile.Role.SUPPORT:
            return Complaint.objects.filter(
                assigned_to=user
            ).order_by("-created_at")

        # Customers can view their own complaints only.
        customer = getattr(user, "customer", None)

        if customer:
            return Complaint.objects.filter(
                customer=customer
            ).order_by("-created_at")

        raise PermissionDenied(
            "You do not have permission to view complaints."
        )

    def perform_create(self, serializer):

        user = self.request.user
        profile = getattr(user, "profile", None)
        customer = getattr(user, "customer", None)

        # Customers can create complaints for themselves.
        if customer and not profile:

            complaint = serializer.save(
                customer=customer,
                assigned_to=None,
            )

        # Only administrators can create complaints for customers.
        elif profile and profile.role == AccountProfile.Role.ADMIN:

            complaint = serializer.save()

        else:
            raise PermissionDenied(
                "You do not have permission to create complaints."
            )

        ComplaintActivity.objects.create(
            complaint=complaint,
            actor=user,
            activity_type=ComplaintActivity.ActivityType.CREATED,
            description=(
                f"Complaint '{complaint.title}' was created."
            ),
        )

    def perform_update(self, serializer):

        user = self.request.user
        profile = getattr(user, "profile", None)

        # Customers cannot update complaints.
        if getattr(user, "customer", None):
            raise PermissionDenied(
                "Customers cannot directly update complaints."
            )

        if not profile:
            raise PermissionDenied(
                "Your account has no assigned role."
            )

        # Support staff can update only assigned complaints.
        if profile.role == AccountProfile.Role.SUPPORT:

            if serializer.instance.assigned_to_id != user.pk:
                raise PermissionDenied(
                    "You can update only complaints assigned to you."
                )

            submitted_fields = set(self.request.data.keys())

            if not submitted_fields.issubset({"status"}):
                raise PermissionDenied(
                    "Support staff can only update complaint status."
                )

        elif profile.role != AccountProfile.Role.ADMIN:
            raise PermissionDenied(
                "You do not have permission to update complaints."
            )

        # Only administrators can change assignments.
        if "assigned_to" in self.request.data and not self.is_admin():
            raise PermissionDenied(
                "Only administrators can assign complaints to staff."
            )

        old_assigned_to = serializer.instance.assigned_to
        old_status = serializer.instance.status

        # Validate status transition.
        new_status = serializer.validated_data.get(
            "status",
            old_status
        )

        if new_status != old_status:

            allowed_statuses = self.ALLOWED_STATUS_TRANSITIONS.get(
                old_status,
                []
            )

            if new_status not in allowed_statuses:
                raise ValidationError({
                    "status": (
                        f"Invalid status transition from "
                        f"{old_status} to {new_status}. "
                        f"Allowed next statuses: "
                        f"{', '.join(allowed_statuses) if allowed_statuses else 'None'}."
                    )
                })

        # Save after validation.
        complaint = serializer.save()

        new_assigned_to = complaint.assigned_to
        new_status = complaint.status

        # Record assignment or reassignment activity.
        if (
            new_assigned_to is not None
            and (
                old_assigned_to is None
                or old_assigned_to.pk != new_assigned_to.pk
            )
        ):

            old_name = (
                old_assigned_to.username
                if old_assigned_to else "Unassigned"
            )

            ComplaintActivity.objects.create(
                complaint=complaint,
                actor=user,
                activity_type=ComplaintActivity.ActivityType.ASSIGNED,
                description=(
                    f"Complaint assigned to "
                    f"{new_assigned_to.username}."
                ),
                old_value=old_name,
                new_value=new_assigned_to.username,
            )

            # Preserve assignment notification.
            Notification.objects.create(
                recipient=new_assigned_to,
                complaint=complaint,
                notification_type=Notification.NotificationType.ASSIGNED,
                message=(
                    f"A complaint has been assigned to you: "
                    f"{complaint.title}"
                ),
            )

        # Record status change activity using the model helper.
        if old_status != new_status:

            ComplaintActivity.record_status_change(
                complaint=complaint,
                old_status=old_status,
                new_status=new_status,
                actor=user,
            )

            # Preserve status notifications.
            recipients = set()

            if new_assigned_to is not None:
                recipients.add(new_assigned_to.pk)

            admin_profiles = AccountProfile.objects.filter(
                role=AccountProfile.Role.ADMIN
            ).select_related("user")

            for admin_profile in admin_profiles:
                recipients.add(admin_profile.user.pk)

            for user_id in recipients:

                Notification.objects.create(
                    recipient_id=user_id,
                    complaint=complaint,
                    notification_type=(
                        Notification.NotificationType.RESOLVED
                        if new_status == Complaint.Status.RESOLVED
                        else Notification.NotificationType.UPDATED
                    ),
                    message=(
                        f"Complaint '{complaint.title}' status changed "
                        f"from {old_status} to {new_status}."
                    ),
                )

    def perform_destroy(self, instance):

        if not self.is_admin():
            raise PermissionDenied(
                "Only administrators can delete complaints."
            )

        instance.delete()


class ComplaintNoteViewSet(viewsets.ModelViewSet):

    serializer_class = ComplaintNoteSerializer

    http_method_names = [
        "get",
        "post",
        "head",
        "options",
    ]

    def get_queryset(self):

        user = self.request.user
        profile = getattr(user, "profile", None)

        if not profile:
            raise PermissionDenied(
                "Your account has no assigned role."
            )

        if profile.role == AccountProfile.Role.ADMIN:
            return ComplaintNote.objects.all().order_by("-created_at")

        if profile.role == AccountProfile.Role.SUPPORT:
            return ComplaintNote.objects.filter(
                complaint__assigned_to=user
            ).order_by("-created_at")

        raise PermissionDenied(
            "You do not have permission to view notes."
        )

    def perform_create(self, serializer):

        user = self.request.user
        profile = getattr(user, "profile", None)

        if not profile or profile.role != AccountProfile.Role.SUPPORT:
            raise PermissionDenied(
                "Only support staff can add complaint notes."
            )

        complaint_id = self.request.data.get("complaint")

        try:
            complaint = Complaint.objects.get(
                pk=complaint_id,
                assigned_to=user,
            )
        except Complaint.DoesNotExist:
            raise PermissionDenied(
                "You can add notes only to complaints assigned to you."
            )

        serializer.save(
            complaint=complaint,
            staff=user,
        )

        ComplaintActivity.objects.create(
            complaint=complaint,
            actor=user,
            activity_type=ComplaintActivity.ActivityType.NOTE_ADDED,
            description=(
                f"{user.username} added an investigation note."
            ),
            new_value="Investigation note added",
        )


class ComplaintActivityViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = ComplaintActivitySerializer

    def get_queryset(self):

        user = self.request.user
        profile = getattr(user, "profile", None)

        if profile and profile.role == AccountProfile.Role.ADMIN:

            return ComplaintActivity.objects.select_related(
                "complaint",
                "actor"
            ).all().order_by("created_at")

        if profile and profile.role == AccountProfile.Role.SUPPORT:

            return ComplaintActivity.objects.select_related(
                "complaint",
                "actor"
            ).filter(
                complaint__assigned_to=user
            ).order_by("created_at")

        customer = getattr(user, "customer", None)

        if customer:

            return ComplaintActivity.objects.select_related(
                "complaint",
                "actor"
            ).filter(
                complaint__customer=customer
            ).order_by("created_at")

        raise PermissionDenied(
            "You do not have permission to view complaint activities."
        )
