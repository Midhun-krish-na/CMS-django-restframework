from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets, filters
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from django.db import IntegrityError

from .models import Patient, Doctor, Appointment, Staff, Role, Specialization
from .serializers import (
    PatientSerializer,
    DoctorSerializer,
    AppointmentSerializer,
    SignupSerializer,
    LoginSerializer,
    StaffSerializer  # Imported to resolve PatientSerializer fallback issue
)

# ==========================================
# EPIC: AUTHENTICATION & ACCESS CONTROL
# ==========================================

class SignupView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """Task 6: Implements logout functionality and token invalidation."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.user.auth_token.delete()
        return Response({"detail": "Successfully logged out and token invalidated."}, status=status.HTTP_200_OK)


# ==========================================
# EPIC: STAFF MANAGEMENT
# ==========================================

class StaffViewSet(viewsets.ModelViewSet):
    """
    Tasks 9, 10, 15, 16, 21, 22, 26, 27, 28:
    Full Staff Management lifecycle with field validations, unique checks,
    soft deletion, and lookups.
    """
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer  # Fixed: Mapped cleanly to StaffSerializer
    permission_classes = [IsAuthenticated]
    
    # Task 28: Implement search/filter by name or role
    filter_backends = [filters.SearchFilter]
    search_fields = ['full_name', 'role__role_name']

    def create(self, request, *args, **kwargs):
        """Tasks 10, 13, 14: Valid data entry with strict error reporting."""
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            # Task 18: Prevent duplicate username/email/identity updates
            return Response({"error": "Duplicate data violation encountered."}, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        """Tasks 17, 18, 19: Validates fields and checks uniqueness on update."""
        try:
            return super().update(request, *args, **kwargs)
        except IntegrityError:
            return Response({"error": "Update failed. Field values conflict with existing staff records."}, status=status.HTTP_400_BAD_REQUEST)

    def perform_destroy(self, instance):
        """Task 22, 23: Soft Delete enforcement instead of hard database dropping."""
        instance.is_active = False
        instance.save()
        if instance.user:
            instance.user.is_active = False
            instance.user.save()

    @action(detail=True, methods=['patch'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        """Tasks 20, 21, 24: Direct API hook triggered by UI Deactivate button."""
        staff = self.get_object()
        self.perform_destroy(staff)
        return Response({"detail": "Staff member deactivated successfully."}, status=status.HTTP_200_OK)


# ==========================================
# EPIC: DOCTOR MANAGEMENT
# ==========================================

class DoctorViewSet(viewsets.ModelViewSet):
    """Tasks 31, 34, 36, 37, 38, 39: Manages profiles, fees, and system availability."""
    queryset = Doctor.objects.all()  # Fixed: Added to prevent DRF basename lookup errors
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Task 38: Excludes deactivated doctors from appointment lists when filtered."""
        queryset = Doctor.objects.all()
        active_only = self.request.query_params.get('active_only', 'false')
        if active_only.lower() == 'true':
            return queryset.filter(is_active=True, staff__is_active=True)
        return queryset

    @action(detail=True, methods=['patch'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        """Tasks 37, 39: Explicitly deactivates doctor availability."""
        doctor = self.get_object()
        doctor.is_active = False
        doctor.save()
        return Response({"detail": "Doctor profile set to inactive."}, status=status.HTTP_200_OK)


class SpecializationViewSet(viewsets.ModelViewSet):
    """Tasks 40, 41, 42, 43, 44: Handles specialization registry for dropdowns."""
    queryset = Specialization.objects.all()
    serializer_class = DoctorSerializer  # Fixed: Switched from PatientSerializer placeholder
    permission_classes = [IsAuthenticated]


# ==========================================
# EPIC: ROLE MANAGEMENT
# ==========================================

class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    """Tasks 46, 47, 48, 49: Fetches roles for dropdown entry selection."""
    queryset = Role.objects.filter(is_active=True)
    serializer_class = StaffSerializer  # Fixed: Switched from PatientSerializer placeholder
    permission_classes = [IsAuthenticated]


# ==========================================
# TEMPORARY PLACEHOLDERS FOR ADJACENT FLOWS
# ==========================================

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
