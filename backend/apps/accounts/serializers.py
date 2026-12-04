
from rest_framework import serializers # type: ignore
from django.contrib.auth import get_user_model # type: ignore
from .models import AccountProfile

User = get_user_model()


class ObjectIdUserField(serializers.PrimaryKeyRelatedField):
    def to_representation(self, value):
        return str(value.pk)


class AccountProfileSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    user = ObjectIdUserField(queryset=User.objects.all())
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = AccountProfile
        fields = [
            "id",
            "user",
            "username",
            "email",
            "role",
            "phone",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "username",
            "email",
            "created_at",
            "updated_at",
        ]


class OwnerAdminCreateSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )

        try:
            AccountProfile.objects.create(
                user=user,
                role=AccountProfile.Role.ADMIN,
                phone=validated_data.get("phone", ""),
            )
        except Exception:
            user.delete()
            raise

        return user


class SupportCreateSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    phone = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True
    )

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )

        try:
            AccountProfile.objects.create(
                user=user,
                role=AccountProfile.Role.SUPPORT,
                phone=validated_data.get("phone", ""),
            )
        except Exception:
            user.delete()
            raise

        return user
