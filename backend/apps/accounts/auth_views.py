
import os
import secrets

from django.contrib.auth import authenticate, login, logout, get_user_model # type: ignore
from django.middleware.csrf import get_token # type: ignore

from rest_framework.decorators import api_view, permission_classes # type: ignore
from rest_framework.permissions import AllowAny, IsAuthenticated # type: ignore
from rest_framework.response import Response # type: ignore
from rest_framework import status # type: ignore

from .models import AccountProfile
from apps.customers.models import Customer


User = get_user_model()


@api_view(["GET"])
@permission_classes([AllowAny])
def csrf_token(request):
    return Response({
        "csrfToken": get_token(request)
    })


@api_view(["POST"])
@permission_classes([AllowAny])
def initial_owner_setup(request):

    setup_key = os.environ.get("OWNER_SETUP_KEY", "")
    supplied_key = request.data.get("setup_key", "")

    if not setup_key:
        return Response(
            {"detail": "Owner setup is not configured."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    if not isinstance(supplied_key, str) or not secrets.compare_digest(
        supplied_key, setup_key
    ):
        return Response(
            {"detail": "Invalid setup key."},
            status=status.HTTP_403_FORBIDDEN,
        )

    if AccountProfile.objects.filter(
        role=AccountProfile.Role.OWNER
    ).exists():
        return Response(
            {"detail": "An Owner account already exists."},
            status=status.HTTP_403_FORBIDDEN,
        )

    username = request.data.get("username", "").strip()
    email = request.data.get("email", "").strip()
    password = request.data.get("password", "")

    if not username or not email or not password:
        return Response(
            {"detail": "Username, email and password are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if len(password) < 8:
        return Response(
            {"detail": "Password must contain at least 8 characters."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"username": "This username is already taken."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if User.objects.filter(email=email).exists():
        return Response(
            {"email": "This email is already registered."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = None

    try:
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        AccountProfile.objects.create(
            user=user,
            role=AccountProfile.Role.OWNER,
        )

    except Exception:
        if user is not None:
            user.delete()

        return Response(
            {"detail": "Unable to create Owner account."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {
            "message": "Initial Owner account created successfully.",
            "username": user.username,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"detail": "Username and password are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(
        request,
        username=username,
        password=password,
    )

    if user is None:
        return Response(
            {"detail": "Invalid username or password."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not user.is_active:
        return Response(
            {"detail": "This account is inactive."},
            status=status.HTTP_403_FORBIDDEN,
        )

    profile = getattr(user, "profile", None)

    if profile:
        role = profile.role
    else:
        customer = getattr(user, "customer", None)

        if customer is None:
            return Response(
                {"detail": "Account profile not found."},
                status=status.HTTP_403_FORBIDDEN,
            )

        role = "CUSTOMER"

    login(request, user)

    return Response({
        "message": "Login successful.",
        "user": {
            "id": str(user.pk),
            "username": user.username,
            "email": user.email,
            "role": role,
        },
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    logout(request)

    return Response({
        "message": "Logout successful."
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_user(request):
    user = request.user

    profile = getattr(user, "profile", None)

    if profile:
        role = profile.role
    else:
        customer = getattr(user, "customer", None)

        if customer is None:
            return Response(
                {"detail": "Account profile not found."},
                status=status.HTTP_403_FORBIDDEN,
            )

        role = "CUSTOMER"

    return Response({
        "id": str(user.pk),
        "username": user.username,
        "email": user.email,
        "role": role,
    })
