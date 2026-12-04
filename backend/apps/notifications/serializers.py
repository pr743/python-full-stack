from rest_framework import serializers # type: ignore
from .models import Notification


class ObjectIdRelatedField(serializers.PrimaryKeyRelatedField):

    def to_representation(self, value):
        return str(value.pk)


class NotificationSerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)

    recipient = ObjectIdRelatedField(read_only=True)
    complaint = ObjectIdRelatedField(read_only=True)

    class Meta:
        model = Notification

        fields = [
            "id",
            "recipient",
            "complaint",
            "notification_type",
            "message",
            "is_read",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "recipient",
            "complaint",
            "notification_type",
            "message",
            "created_at",
        ]
