from rest_framework import serializers # type: ignore
from django.contrib.auth import get_user_model # type: ignore

from .models import Complaint, ComplaintNote, ComplaintActivity
from apps.customers.models import Customer
from apps.accounts.models import AccountProfile




User = get_user_model()


class ObjectIdRelatedField(serializers.PrimaryKeyRelatedField):

    def to_representation(self, value):
        return str(value.pk)


class ComplaintSerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)

    customer = ObjectIdRelatedField(
        queryset=Customer.objects.all()
    )

    assigned_to = ObjectIdRelatedField(
        queryset=User.objects.filter(
            profile__role__in=[
                AccountProfile.Role.ADMIN,
                AccountProfile.Role.SUPPORT,
            ]
        ),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Complaint

        fields = [
            "id",
            "customer",
            "assigned_to",
            "title",
            "description",
            "category",
            "priority",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class ComplaintNoteSerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)

    staff = serializers.CharField(
        source="staff.username",
        read_only=True
    )

    complaint = serializers.CharField(
        source="complaint.id",
        read_only=True
    )

    class Meta:
        model = ComplaintNote

        fields = [
            "id",
            "complaint",
            "staff",
            "note",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "complaint",
            "staff",
            "created_at",
        ]


class ComplaintActivitySerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)

    complaint = serializers.CharField(
        source="complaint.id",
        read_only=True
    )

    actor = serializers.SerializerMethodField()

    class Meta:
        model = ComplaintActivity

        fields = [
            "id",
            "complaint",
            "actor",
            "activity_type",
            "description",
            "old_value",
            "new_value",
            "created_at",
        ]

        read_only_fields = fields

    def get_actor(self, obj):
        if obj.actor:
            return obj.actor.username

        return "System"




class CustomerComplaintSerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)

    class Meta:
        model = Complaint

        fields = [
            "id",
            "title",
            "description",
            "category",
            "priority",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "priority",
            "status",
            "created_at",
            "updated_at",
        ]
