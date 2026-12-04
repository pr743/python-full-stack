from django.contrib import admin # type: ignore
from django.urls import path, include # type: ignore

urlpatterns = [
    path("admin/", admin.site.urls),

    # Customer API
    path("api/", include("apps.customers.urls")),

    # Complaint API
    path("api/", include("apps.complaints.urls")),
    
    
    # Accounts API
    path("api/", include("apps.accounts.urls")),
    
    
    # Notification API
    path("api/", include("apps.notifications.urls")),

    # REST Framework login/logout
    path("api-auth/", include("rest_framework.urls")),
]