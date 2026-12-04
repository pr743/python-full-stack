
from rest_framework import viewsets, status # type: ignore
from rest_framework.views import APIView # type: ignore
from rest_framework.permissions import IsAuthenticated, BasePermission # type: ignore
from rest_framework.response import Response # type: ignore

from .models import AccountProfile
from .serializers import (
    AccountProfileSerializer,
    OwnerAdminCreateSerializer,
    SupportCreateSerializer,
)


class IsAdminProfile(BasePermission):
    message = "Only administrators can access account profiles."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        profile = getattr(user, "profile", None)

        return bool(
            profile and profile.role == AccountProfile.Role.ADMIN
        )


class AccountProfileViewSet(viewsets.ModelViewSet):
    serializer_class = AccountProfileSerializer
    permission_classes = [IsAuthenticated, IsAdminProfile]

    def get_queryset(self):
        return AccountProfile.objects.all().order_by("-created_at")


class IsOwnerProfile(BasePermission):
    message = "Only the Owner can manage administrator accounts."

    def has_permission(self, request, view):
        user = request.user 

        if not user or not user.is_authenticated:
            return False

        profile = getattr(user, "profile", None)

        return bool(
            profile and profile.role == AccountProfile.Role.OWNER
        )


class OwnerAdminCreateView(APIView):
    permission_classes = [IsAuthenticated, IsOwnerProfile]

    def post(self, request):
        serializer = OwnerAdminCreateSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            return Response(
                {
                    "message": "Administrator account created successfully.",
                    "id": str(user.pk),
                    "username": user.username,
                    "email": user.email,
                    "role": "ADMIN",
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )


class OwnerAdminListView(APIView):
    permission_classes = [IsAuthenticated, IsOwnerProfile]

    def get(self, request):
        admins = AccountProfile.objects.filter(
            role=AccountProfile.Role.ADMIN
        ).order_by("-created_at")

        serializer = AccountProfileSerializer(admins, many=True)

        return Response(serializer.data)


class AdminSupportCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminProfile]

    def post(self, request):
        serializer = SupportCreateSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            return Response(
                {
                    "message": "Support account created successfully.",
                    "id": str(user.pk),
                    "username": user.username,
                    "email": user.email,
                    "role": "SUPPORT",
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )
