from django.contrib.auth.models import User, Group
from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.authtoken.models import Token
from .models import Patient, Doctor, Appointment

class SignupSerializer(serializers.ModelSerializer):
    group_name = serializers.ChoiceField(choices=['Patient', 'Doctor', 'Administrator'], write_only=True, required=True)
    token = serializers.SerializerMethodField()

    class Meta: 
        model = User
        fields = ['username', 'password', 'group_name', 'token']
        extra_kwargs = {
            'password': {'write_only': True, 'style': {'input_type': 'password'}, 'min_length': 8}
        }

    def get_token(self, obj):
        # Safely fetches or generates token for the instance
        token, _ = Token.objects.get_or_create(user=obj)
        return token.key

    def create(self, validated_data):
        group_name = validated_data.pop("group_name")
        password = validated_data.pop("password")
        
        # Safe built-in method hashes password and creates record
        user = User.objects.create_user(password=password, **validated_data)
        
        # Enforces restricted, existing groups
        try:
            group = Group.objects.get(name=group_name)
            user.groups.add(group)
        except Group.DoesNotExist:
            raise serializers.ValidationError({"group_name": "Specified role does not exist."})
            
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    token = serializers.CharField(read_only=True)
    roles = serializers.ListField(child=serializers.CharField(), read_only=True)

    def validate(self, data):
        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            raise serializers.ValidationError("Both fields are strictly required.")

        user = authenticate(username=username, password=password)

        if not user:
            raise serializers.ValidationError("Invalid username or password.")

        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")

        token, _ = Token.objects.get_or_create(user=user)

        return {
            "token": token.key,
            "roles": list(user.groups.values_list('name', flat=True))
        }
    
class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'

class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = '__all__'

class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = '__all__'
