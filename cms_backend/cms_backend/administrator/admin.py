from django.contrib import admin
from .models import (
    Role, Specialization, Staff, Doctor, Membership, Patient, Appointment,
    Consultation, MedicineCategory, Medicine, MedicineStock, MedicinePrescription,
    LabTestCategory, LabTest, LabTestPrescription
)

# --- 1. USER & ACCESS CONFIGURATIONS ---

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('role_id', 'role_name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('role_name',)

@admin.register(Specialization)
class SpecializationAdmin(admin.ModelAdmin):
    list_display = ('specialization_id', 'specialization_name')
    search_fields = ('specialization_name',)

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('staff_id', 'full_name', 'role', 'mobile_number', 'joining_date', 'is_active')
    list_filter = ('is_active', 'role', 'gender')
    search_fields = ('full_name', 'mobile_number', 'user__username')
    date_hierarchy = 'joining_date'

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('doctor_id', 'get_name', 'specialization', 'consultation_fee', 'is_active')
    list_filter = ('is_active', 'specialization')
    search_fields = ('staff__full_name', 'specialization__specialization_name')

    def get_name(self, obj):
        return obj.staff.full_name
    get_name.short_description = 'Doctor Name'

# --- 2. PATIENT & CLINIC APPOINTMENTS ---

@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ('membership_id', 'membership_type', 'is_active')
    list_filter = ('is_active',)

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'patient_name', 'gender', 'mobile_number', 'membership', 'is_active')
    list_filter = ('is_active', 'gender', 'membership')
    search_fields = ('patient_name', 'mobile_number', 'patient_id')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_id', 'appointment_date', 'token_number', 'consultation_status', 'patient', 'doctor')
    list_filter = ('consultation_status', 'is_active', 'appointment_date')
    search_fields = ('patient__patient_name', 'doctor__staff__full_name', 'token_number')
    date_hierarchy = 'appointment_date'

# --- 3. CLINICAL ENCOUNTERS & LOGS ---

@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('consultation_id', 'appointment', 'diagnosis', 'created_date')
    search_fields = ('appointment__patient__patient_name', 'diagnosis', 'symptoms')
    date_hierarchy = 'created_date'

# --- 4. PHARMACY INVENTORY TRACKING ---

@admin.register(MedicineCategory)
class MedicineCategoryAdmin(admin.ModelAdmin):
    list_display = ('medicine_category_id', 'medicine_category_name')

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('medicine_id', 'medicine_name', 'medicine_category', 'expiry_date', 'is_active')
    list_filter = ('is_active', 'medicine_category', 'expiry_date')
    search_fields = ('medicine_name',)

@admin.register(MedicineStock)
class MedicineStockAdmin(admin.ModelAdmin):
    list_display = ('medicine', 'stock_in_hand', 'reorder_level', 'purchase', 'issuance', 'is_low_stock')
    list_filter = ('is_active',)
    search_fields = ('medicine__medicine_name',)

    def is_low_stock(self, obj):
        return obj.stock_in_hand <= obj.reorder_level
    is_low_stock.boolean = True
    is_low_stock.short_description = 'Low Threshold Alert'

@admin.register(MedicinePrescription)
class MedicinePrescriptionAdmin(admin.ModelAdmin):
    list_display = ('medicine_prescription_id', 'appointment', 'medicine', 'dosage', 'frequency', 'duration')
    search_fields = ('appointment__patient__patient_name', 'medicine__medicine_name')

# --- 5. LABORATORY WORKFLOW ---

@admin.register(LabTestCategory)
class LabTestCategoryAdmin(admin.ModelAdmin):
    list_display = ('lab_test_category_id', 'lab_test_category_name')

@admin.register(LabTest)
class LabTestAdmin(admin.ModelAdmin):
    list_display = ('lab_test_id', 'test_name', 'lab_test_category', 'amount', 'sample_required')
    list_filter = ('is_active', 'lab_test_category')
    search_fields = ('test_name',)

@admin.register(LabTestPrescription)
class LabTestPrescriptionAdmin(admin.ModelAdmin):
    list_display = ('lab_test_prescription_id', 'appointment', 'lab_test', 'lab_test_value', 'created_date')
    list_filter = ('is_active', 'created_date')
    search_fields = ('appointment__patient__patient_name', 'lab_test__test_name')
