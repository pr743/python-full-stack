
from rest_framework import viewsets # type: ignore
from rest_framework.decorators import api_view, permission_classes # type: ignore
from rest_framework.permissions import AllowAny # type: ignore
from rest_framework.response import Response # type: ignore
from rest_framework import status # type: ignore

from .models import Customer
from .serializers import (
    CustomerSerializer,
    CustomerRegistrationSerializer,
)


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by("-created_at")
    serializer_class = CustomerSerializer


@api_view(["POST"])
@permission_classes([AllowAny])
def customer_register(request):
    serializer = CustomerRegistrationSerializer(data=request.data)

    if serializer.is_valid():
        customer = serializer.save()

        return Response(
            {
                "message": "Customer registration successful.",
                "customer": {
                    "id": str(customer.pk),
                    "name": customer.name,
                    "username": customer.user.username,
                    "email": customer.email,
                },
            },
            status=status.HTTP_201_CREATED,
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )
