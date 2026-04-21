"""
URL configuration for pop_key project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from locker.views import (
    AvailableLockerListView, CreateReservationView, ReleaseLockerView,
    RegisterView, LockerViewSet
)

router = DefaultRouter()
router.register(r'lockers', LockerViewSet, basename='locker')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/lockers/available/', AvailableLockerListView.as_view(), name='available-lockers'),
    path('api/auth/register/', RegisterView.as_view(), name='auth_register'),
    path('api/auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # Reservation Endpoints [cite: 82, 85]
    path('api/reservations/', CreateReservationView.as_view(), name='create-reservation'),
    path('api/reservations/<int:pk>/release/', ReleaseLockerView.as_view(), name='release-locker'),

    path('api/', include(router.urls)),
]