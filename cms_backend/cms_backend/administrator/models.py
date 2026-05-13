from django.db import models

# --- 1. USER & ACCESS MANAGEMENT ---

class Role(models.Model):
    role_id = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.role_name

class Specialization(models.Model):
    specialization_id = models.AutoField(primary_key=True)
    specialization_name = models.CharField(max_length=255)

    def __str__(self):
        return self.specialization_name

class Staff(models.Model):
    staff_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=255)
    gender = models.CharField(max_length=10)
    joining_date = models.DateField()
    mobile_number = models.CharField(max_length=15)
    user_name = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

class Doctor(models.Model):
    doctor_id = models.AutoField(primary_key=True)
    staff = models.OneToOneField(Staff, on_delete=models.CASCADE)
    specialization = models.ForeignKey(Specialization, on_delete=models.CASCADE)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)

# --- 2. PATIENT & APPOINTMENT MANAGEMENT ---

class Membership(models.Model):
    membership_id = models.AutoField(primary_key=True)
    membership_type = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

class Patient(models.Model):
    patient_id = models.AutoField(primary_key=True)
    patient_name = models.CharField(max_length=255)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10)
    mobile_number = models.CharField(max_length=15)
    address = models.TextField()
    membership = models.ForeignKey(Membership, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)

class Appointment(models.Model):
    appointment_id = models.AutoField(primary_key=True)
    appointment_date = models.DateTimeField()
    token_number = models.IntegerField()
    consultation_status = models.CharField(max_length=50)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

# --- 3. CLINICAL CONSULTATION ---

class Consultation(models.Model):
    consultation_id = models.AutoField(primary_key=True)
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE)
    symptoms = models.TextField()
    diagnosis = models.TextField()
    notes = models.TextField(blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

# --- 4. PHARMACY & INVENTORY ---

class MedicineCategory(models.Model):
    medicine_category_id = models.AutoField(primary_key=True)
    medicine_category_name = models.CharField(max_length=100)

class Medicine(models.Model):
    medicine_id = models.AutoField(primary_key=True)
    medicine_name = models.CharField(max_length=255)
    manufacturing_date = models.DateField()
    expiry_date = models.DateField()
    unit = models.CharField(max_length=50)
    medicine_category = models.ForeignKey(MedicineCategory, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

class MedicineStock(models.Model):
    medicine_stock_id = models.AutoField(primary_key=True)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    stock_in_hand = models.IntegerField()
    reorder_level = models.IntegerField()
    purchase = models.IntegerField(default=0)
    issuance = models.IntegerField(default=0)
    created_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

class MedicinePrescription(models.Model):
    medicine_prescription_id = models.AutoField(primary_key=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    duration = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

# --- 5. LABORATORY MANAGEMENT ---

class LabTestCategory(models.Model):
    lab_test_category_id = models.AutoField(primary_key=True)
    lab_test_category_name = models.CharField(max_length=100)

class LabTest(models.Model):
    lab_test_id = models.AutoField(primary_key=True)
    test_name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reference_min_range = models.CharField(max_length=50)
    reference_max_range = models.CharField(max_length=50)
    sample_required = models.CharField(max_length=100)
    lab_test_category = models.ForeignKey(LabTestCategory, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

class LabTestPrescription(models.Model):
    lab_test_prescription_id = models.AutoField(primary_key=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    lab_test = models.ForeignKey(LabTest, on_delete=models.CASCADE)
    lab_test_value = models.CharField(max_length=255, blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)