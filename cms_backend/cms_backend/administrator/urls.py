from rest_framework.routers import DefaultRouter
from django.urls import path, include

from .views import (
    PatientViewSet,
    DoctorViewSet,
    AppointmentViewSet,
    StaffViewSet,          # Added for Task 9, 16, 21, 26, 27
    SpecializationViewSet, # Added for Task 40, 41, 42
    RoleViewSet,           # Added for Task 46, 47
    SignupView,
    LoginView,
    LogoutView             # Added for Task 6
)

router = DefaultRouter()

# Core Administrative Domain Registration Paths
router.register(r'staff', StaffViewSet, basename='staff')
router.register(r'doctors', DoctorViewSet, basename='doctor')
router.register(r'specializations', SpecializationViewSet, basename='specialization')
router.register(r'roles', RoleViewSet, basename='role')

# General Context Registrations
router.register(r'patients', PatientViewSet, basename='patient')
router.register(r'appointments', AppointmentViewSet, basename='appointment')

urlpatterns = [
    # Epic: Authentication & Access Control Paths
    path('auth/signup/', SignupView.as_view(), name='api-signup'),
    path('auth/login/', LoginView.as_view(), name='api-login'),
    path('auth/logout/', LogoutView.as_view(), name='api-logout'), # Task 6 path mapping

    # Unified ViewSet Router Includes
    path('', include(router.urls)),
]
