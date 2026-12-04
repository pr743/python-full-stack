
from django.urls import path # type: ignore
from rest_framework.routers import DefaultRouter # type: ignore

from .views import AccountProfileViewSet
from .auth_views import (
    csrf_token,
    login_view,
    logout_view,
    current_user,
    initial_owner_setup,
)
from apps.customers.views import customer_register

from .views import AccountProfileViewSet, OwnerAdminCreateView,OwnerAdminListView,AdminSupportCreateView


router = DefaultRouter()
router.register("accounts", AccountProfileViewSet, basename="account")


urlpatterns = [
    path("auth/csrf/", csrf_token, name="csrf-token"),
    path("auth/login/", login_view, name="login"),
    path("auth/logout/", logout_view, name="logout"),
    path("auth/me/", current_user, name="current-user"),
    path("auth/register/", customer_register, name="customer-register"),
    path(
    "auth/owner-setup/",
    initial_owner_setup,
    name="initial-owner-setup",
    
),
    
    
    path(
    "owner/admins/create/",
    OwnerAdminCreateView.as_view(),
    name="owner-create-admin",
),
    
    
    path(
    "owner/admins/",
    OwnerAdminListView.as_view(),
    name="owner-admin-list",
),
    
    
    
    
    path(
    "admin/support/create/",
    AdminSupportCreateView.as_view(),
    name="admin-create-support",
),
    
    
    
    
]

urlpatterns += router.urls
