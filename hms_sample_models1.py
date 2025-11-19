from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
        ('patient', 'Patient'),
        ('staff', 'Staff'),
    )
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    phone = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'auth_user'

class Hospital(models.Model):
    HOSPITAL_TYPES = (
        ('public', 'Public'),
        ('private', 'Private'),
        ('specialty', 'Specialty'),
        ('teaching', 'Teaching'),
    )
    
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=HOSPITAL_TYPES)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    website = models.URLField(blank=True)
    established_date = models.DateField()
    capacity = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name

class Department(models.Model):
    department_id = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    head_of_department = models.ForeignKey('Doctor', on_delete=models.SET_NULL, null=True, blank=True, related_name='headed_departments')
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='departments')
    phone_extension = models.CharField(max_length=10, blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.hospital.name}"

class Specialization(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
class Staff(models.Model):
    STAFF_TYPES = (
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
        ('technician', 'Technician'),
        ('administrative', 'Administrative'),
        ('support', 'Support'),
    )
    
    staff_id = models.CharField(max_length=20, unique=True)
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    staff_type = models.CharField(max_length=20, choices=STAFF_TYPES)
    qualification = models.TextField()
    experience_years = models.PositiveIntegerField()
    joining_date = models.DateField()
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        abstract = True

class Doctor(Staff):
    license_number = models.CharField(max_length=50, unique=True)
    specialization = models.ForeignKey(Specialization, on_delete=models.CASCADE)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    available_for_consultation = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name()}"

class Nurse(Staff):
    license_number = models.CharField(max_length=50, unique=True)
    shift = models.CharField(max_length=20, choices=[('morning', 'Morning'), ('evening', 'Evening'), ('night', 'Night')])
    
    def __str__(self):
        return f"Nurse {self.user.get_full_name()}"

class Patient(models.Model):
    BLOOD_GROUPS = (
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    )
    
    patient_id = models.CharField(max_length=20, unique=True)
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    emergency_contact = models.CharField(max_length=15)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUPS)
    allergies = models.TextField(blank=True)
    chronic_conditions = models.TextField(blank=True)
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_policy_number = models.CharField(max_length=50, blank=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.patient_id})"
    
class Appointment(models.Model):
    STATUS_CHOICES = (
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    )
    
    appointment_id = models.UUIDField(default=uuid.uuid4, unique=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    appointment_date = models.DateTimeField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    priority = models.CharField(max_length=10, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')], default='medium')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-appointment_date']

class MedicalRecord(models.Model):
    RECORD_TYPES = (
        ('consultation', 'Consultation'),
        ('lab_result', 'Lab Result'),
        ('imaging', 'Imaging'),
        ('prescription', 'Prescription'),
        ('surgery', 'Surgery'),
        ('emergency', 'Emergency'),
    )
    
    record_id = models.UUIDField(default=uuid.uuid4, unique=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    record_type = models.CharField(max_length=20, choices=RECORD_TYPES)
    diagnosis = models.TextField()
    symptoms = models.TextField()
    treatment_plan = models.TextField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']

class VitalSigns(models.Model):
    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name='vital_signs')
    blood_pressure_systolic = models.PositiveIntegerField()
    blood_pressure_diastolic = models.PositiveIntegerField()
    heart_rate = models.PositiveIntegerField()
    temperature = models.DecimalField(max_digits=3, decimal_places=1)
    respiratory_rate = models.PositiveIntegerField()
    oxygen_saturation = models.DecimalField(max_digits=3, decimal_places=1, validators=[MinValueValidator(0), MaxValueValidator(100)])
    height = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    @property
    def bmi(self):
        if self.height and self.weight:
            return round(self.weight / ((self.height/100) ** 2), 2)
        return None

class Medication(models.Model):
    MEDICATION_TYPES = (
        ('tablet', 'Tablet'),
        ('capsule', 'Capsule'),
        ('syrup', 'Syrup'),
        ('injection', 'Injection'),
        ('ointment', 'Ointment'),
        ('inhaler', 'Inhaler'),
    )
    
    drug_code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    generic_name = models.CharField(max_length=100)
    medication_type = models.CharField(max_length=20, choices=MEDICATION_TYPES)
    manufacturer = models.CharField(max_length=100)
    dosage_strength = models.CharField(max_length=50)
    unit = models.CharField(max_length=20)
    price_per_unit = models.DecimalField(max_digits=8, decimal_places=2)
    stock_quantity = models.PositiveIntegerField()
    min_stock_level = models.PositiveIntegerField()
    expiry_date = models.DateField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} ({self.dosage_strength})"

class Prescription(models.Model):
    prescription_id = models.UUIDField(default=uuid.uuid4, unique=True)
    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name='prescriptions')
    medication = models.ForeignKey(Medication, on_delete=models.CASCADE)
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    duration = models.CharField(max_length=50)
    quantity = models.PositiveIntegerField()
    instructions = models.TextField(blank=True)
    is_dispensed = models.BooleanField(default=False)
    prescribed_date = models.DateTimeField(auto_now_add=True)
    
    @property
    def total_cost(self):
        return self.quantity * self.medication.price_per_unit

class LabTest(models.Model):
    TEST_TYPES = (
        ('blood', 'Blood Test'),
        ('urine', 'Urine Test'),
        ('imaging', 'Imaging'),
        ('biopsy', 'Biopsy'),
        ('culture', 'Culture'),
    )
    
    test_code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    test_type = models.CharField(max_length=20, choices=TEST_TYPES)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    turnaround_time = models.PositiveIntegerField(help_text="In hours")
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name

class LabOrder(models.Model):
    STATUS_CHOICES = (
        ('ordered', 'Ordered'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    order_id = models.UUIDField(default=uuid.uuid4, unique=True)
    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name='lab_orders')
    test = models.ForeignKey(LabTest, on_delete=models.CASCADE)
    ordered_by = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ordered')
    order_date = models.DateTimeField(auto_now_add=True)
    result = models.TextField(blank=True)
    result_date = models.DateTimeField(null=True, blank=True)
    findings = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-order_date']


class Billing(models.Model):
    PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('partial', 'Partially Paid'),
        ('cancelled', 'Cancelled'),
    )
    
    bill_id = models.UUIDField(default=uuid.uuid4, unique=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True)
    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.SET_NULL, null=True, blank=True)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    medication_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    lab_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    insurance_cover = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    billing_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField()
    
    @property
    def balance_due(self):
        return self.total_amount - self.paid_amount
    
    def save(self, *args, **kwargs):
        self.total_amount = (
            self.consultation_fee + 
            self.medication_charges + 
            self.lab_charges + 
            self.other_charges - 
            self.insurance_cover
        )
        super().save(*args, **kwargs)

class Room(models.Model):
    ROOM_TYPES = (
        ('general', 'General Ward'),
        ('private', 'Private Room'),
        ('icu', 'ICU'),
        ('emergency', 'Emergency'),
        ('operation', 'Operation Theater'),
        ('delivery', 'Delivery Room'),
    )
    
    room_number = models.CharField(max_length=10, unique=True)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    floor = models.PositiveIntegerField()
    bed_capacity = models.PositiveIntegerField()
    available_beds = models.PositiveIntegerField()
    price_per_day = models.DecimalField(max_digits=8, decimal_places=2)
    features = models.TextField(blank=True)
    is_available = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Room {self.room_number}"

class Admission(models.Model):
    STATUS_CHOICES = (
        ('admitted', 'Admitted'),
        ('discharged', 'Discharged'),
        ('transferred', 'Transferred'),
    )
    
    admission_id = models.UUIDField(default=uuid.uuid4, unique=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    admitting_doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    admission_date = models.DateTimeField()
    discharge_date = models.DateTimeField(null=True, blank=True)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='admitted')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-admission_date']