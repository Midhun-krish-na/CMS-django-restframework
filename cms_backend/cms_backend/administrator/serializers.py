from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.authtoken.models import Token
from .models import Patient, Doctor, Appointment, Staff, Role, Specialization

# ==========================================
# EPIC: AUTHENTICATION & ACCESS CONTROL
# ==========================================

class SignupSerializer(serializers.ModelSerializer):
    """
    Tasks 8, 11, 12, 32: Validates data, creates User, 
    and automatically builds a linked Staff or Doctor profile.
    """
    # Expanded choices to match your task specification document explicitly
    ROLE_CHOICES = ['Administrator', 'Receptionist', 'Doctor', 'Pharmacist', 'Lab Technician']
    
    role_name = serializers.ChoiceField(choices=ROLE_CHOICES, write_only=True, required=True)
    full_name = serializers.CharField(write_only=True, max_length=255)
    gender = serializers.CharField(write_only=True, max_length=10)
    joining_date = serializers.DateField(write_only=True)
    mobile_number = serializers.CharField(write_only=True, max_length=15)
    
    # Task 30: Optional fields required only if onboarding a Doctor profile
    specialization_id = serializers.IntegerField(write_only=True, required=False)
    consultation_fee = serializers.DecimalField(write_only=True, max_digits=10, decimal_places=2, required=False)
    
    token = serializers.SerializerMethodField()

    class Meta: 
        model = User
        fields = ['username', 'password', 'role_name', 'full_name', 'gender', 'joining_date', 'mobile_number', 'specialization_id', 'consultation_fee', 'token']
        extra_kwargs = {
            'password': {'write_only': True, 'style': {'input_type': 'password'}, 'min_length': 8}
        }

    def get_token(self, obj):
        token, _ = Token.objects.get_or_create(user=obj)
        return token.key

    def validate(self, data):
        """Task 10, 18: Custom validation mechanics checking database states."""
        # Task 18: Prevent duplicate username registrations
        if User.objects.filter(username=data.get('username')).exists():
            raise serializers.ValidationError({"username": "This username/email is already registered."})
            
        # Task 30: If onboarding a Doctor, ensure clinical data fields exist
        if data.get('role_name') == 'Doctor':
            if not data.get('specialization_id'):
                raise serializers.ValidationError({"specialization_id": "Specialization is required for Doctor roles."})
            if not data.get('consultation_fee'):
                raise serializers.ValidationError({"consultation_fee": "Consultation fee is required for Doctor roles."})
                
        return data

    def create(self, validated_data):
        role_name = validated_data.pop("role_name")
        full_name = validated_data.pop("full_name")
        gender = validated_data.pop("gender")
        joining_date = validated_data.pop("joining_date")
        mobile_number = validated_data.pop("mobile_number")
        
        # Doctor-specific field extraction
        specialization_id = validated_data.pop("specialization_id", None)
        consultation_fee = validated_data.pop("consultation_fee", None)
        password = validated_data.pop("password")
        
        # 1. Create Base Auth User (Task 11: Hashes password cleanly)
        user = User.objects.create_user(password=password, **validated_data)
        
        # 2. Match or create custom Role target entry (Task 12)
        role_obj, _ = Role.objects.get_or_create(role_name=role_name, defaults={'is_active': True})
        
        # 3. Create Custom Staff Record (Task 8, 9)
        staff_profile = Staff.objects.create(
            user=user,
            full_name=full_name,
            gender=gender,
            joining_date=joining_date,
            mobile_number=mobile_number,
            role=role_obj
        )
        
        # 4. Create Linked Doctor Record if role matches (Task 32, 33)
        if role_name == 'Doctor':
            try:
                spec_obj = Specialization.objects.get(pk=specialization_id)
            except Specialization.DoesNotExist:
                raise serializers.ValidationError({"specialization_id": "Invalid Specialization ID provided."})
                
            Doctor.objects.create(
                staff=staff_profile,
                specialization=spec_obj,
                consultation_fee=consultation_fee
            )
            
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    token = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True) # Switch from Django Groups to custom Staff Role

    def validate(self, data):
        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            raise serializers.ValidationError("Both fields are strictly required.")

        user = authenticate(username=username, password=password)

        if not user:
            raise serializers.ValidationError("Invalid username or password.")

        # Task 5, 23: Verify profile activity states to block deactivated accounts
        if not user.is_active:
            raise serializers.ValidationError("User account is deactivated.")

        try:
            staff_profile = Staff.objects.get(user=user)
            if not staff_profile.is_active:
                raise serializers.ValidationError("Staff profile is inactive. Access denied.")
            assigned_role = staff_profile.role.role_name
        except Staff.DoesNotExist:
            assigned_role = "Patient"  # Fallback rule if no staff profile exists

        token, _ = Token.objects.get_or_create(user=user)

        return {
            "token": token.key,
            "role": assigned_role
        }

# ==========================================
# CORE RESOURCE SERIALIZERS
# ==========================================

class StaffSerializer(serializers.ModelSerializer):
    """Tasks 8, 15, 25: Serializer for direct Staff model management."""
    role_name = serializers.CharField(source='role.role_name', read_only=True)

    class Meta:
        model = Staff
        fields = ['staff_id', 'full_name', 'gender', 'joining_date', 'mobile_number', 'role', 'role_name', 'is_active']


class DoctorSerializer(serializers.ModelSerializer):
    """Tasks 30, 35: Serializer for structural Doctor model profile management."""
    doctor_name = serializers.CharField(source='staff.full_name', read_only=True)
    specialization_name = serializers.CharField(source='specialization.specialization_name', read_only=True)

    class Meta:
        model = Doctor
        fields = ['doctor_id', 'staff', 'doctor_name', 'specialization', 'specialization_name', 'consultation_fee', 'is_active']


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = '__all__'
