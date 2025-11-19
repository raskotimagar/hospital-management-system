"""
Django models for an Advanced Hospital Management System.
This single-file collection is organized by conceptual app boundaries (comments)
so you can split into separate apps later (patients, staff, appointments, billing, pharmacy, inventory, labs, etc.).


Notes/suggestions:
-> Split into multiple apps (patients, core, staff, appointments, billing, pharmacy, lab, inventory, emr).
-> Add admin.py, serializers, viewsets, and permissions after models are stable.
-> Use migrations to create DB schema, add indexes and monitors on heavy tables.
-> Consider using Postgres for JSONField and advanced indexing..............
"""
#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
#++++++++++++++++++++++++++++++++ Designed by Raskoti Magar +++++++++++++++++++++++++++++++++++++++++++++++
#++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


from uuid import uuid4
from django.db import models, transaction
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator

User = get_user_model()



# Shared / core mixins & helpers+++++++++++++++++++++++++++++++++++++++++++++++++++++

class TimeStampedModel(models.Model):
    """Adds created/modified timestamps."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    is_active = models.BooleanField(default=True, db_index=True)

    def soft_delete(self):
        self.is_active = False
        self.save(update_fields=["is_active"])

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)

    class Meta:
        abstract = True


# Misc / Audit+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

class AuditLog(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=255)
    model = models.CharField(max_length=255)
    object_id = models.CharField(max_length=255, blank=True)
    data = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.timestamp} - {self.action} - {self.model}"




# Core hospital and organizational*******************(Also wards and beds are in here)**********************
class Organization(UUIDModel, TimeStampedModel, SoftDeleteModel):
    """Hospital or healthcare group."""
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, blank=True, null=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    timezone = models.CharField(max_length=64, default="UTC")
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "hms_organization"

    def __str__(self):
        return self.name


class Department(UUIDModel, TimeStampedModel, SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, blank=True, null=True)
    head = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="headed_departments")

    class Meta:
        unique_together = ("organization", "name")
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.organization.name}"



# Patient app models++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
class Patient(UUIDModel, TimeStampedModel, SoftDeleteModel):
    class Gender(models.TextChoices):
        MALE = "M", "Male"
        FEMALE = "F", "Female"
        OTHER = "O", "Other"
        UNKNOWN = "U", "Unknown"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="patients")
    hospital_id = models.CharField(max_length=64, db_index=True, unique=True)

    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120, blank=True)
    middle_name = models.CharField(max_length=120, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=Gender.choices, default=Gender.UNKNOWN)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    emergency_contact = models.JSONField(default=dict, blank=True)
    identifiers = models.JSONField(default=dict, blank=True)  # e.g., national id, insurance numbers
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        indexes = [models.Index(fields=["hospital_id"])]

    def __str__(self):
        return f"{self.hospital_id} - {self.first_name} {self.last_name}".strip()

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = timezone.now().date()
        born = self.date_of_birth
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


class PatientIdentifier(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="identifiers_set")
    type = models.CharField(max_length=50)
    value = models.CharField(max_length=255)

    class Meta:
        unique_together = ("type", "value")

    def __str__(self):
        return f"{self.type}: {self.value}"



# Staff & HR models++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    permissions = models.JSONField(default=list, blank=True)

    def __str__(self):
        return self.name


class Staff(UUIDModel, TimeStampedModel, SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="staff")
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="staff_profile")
    staff_code = models.CharField(max_length=64, unique=True)
    roles = models.ManyToManyField(Role, blank=True, related_name="staff_members")
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="staff")
    title = models.CharField(max_length=120, blank=True)
    is_clinical = models.BooleanField(default=False)
    qualifications = models.TextField(blank=True)
    work_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["user__last_name", "user__first_name"]

    def __str__(self):
        return f"{self.staff_code} - {self.user.get_full_name()}"
    

class Doctor(models.Model):
    staff = models.OneToOneField(Staff, on_delete=models.CASCADE, related_name="doctor_profile")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="doctors")
    specialization = models.CharField(max_length=255)
    sub_specializations = models.JSONField(default=list, blank=True)
    license_number = models.CharField(max_length=100, blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    education = models.JSONField(default=list, blank=True, help_text="List of qualifications, degrees, or certifications")
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    available_days = models.JSONField(default=list, blank=True)
    available_time_slots = models.JSONField(default=list, blank=True, help_text="List of available time ranges per day")
    room_number = models.CharField(max_length=50, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0, validators=[MinValueValidator(0)])
    is_consultant = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Dr. {self.staff.user.get_full_name()} - {self.specialization}"

    @property
    def full_name(self):
        return f"Dr. {self.staff.user.first_name} {self.staff.user.last_name}"



class Shift(models.Model):
    name = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="shifts")

    def __str__(self):
        return f"{self.name} ({self.start_time} - {self.end_time})"


class StaffSchedule(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name="schedules")
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE)
    date = models.DateField()
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("staff", "shift", "date")

    def __str__(self):
        return f"{self.staff} - {self.date} - {self.shift.name}"



# Wards & Beds++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
class Ward(UUIDModel, TimeStampedModel, SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="wards")
    name = models.CharField(max_length=120)
    floor = models.CharField(max_length=32, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("organization", "name")

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class Bed(UUIDModel, TimeStampedModel):
    ward = models.ForeignKey(Ward, on_delete=models.CASCADE, related_name="beds")
    bed_number = models.CharField(max_length=64)
    is_available = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ("ward", "bed_number")

    def __str__(self):
        return f"{self.ward.name} - Bed {self.bed_number}"


class Admission(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="admissions")
    admitted_by = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.SET_NULL)
    ward = models.ForeignKey(Ward, null=True, blank=True, on_delete=models.SET_NULL)
    bed = models.ForeignKey(Bed, null=True, blank=True, on_delete=models.SET_NULL)
    admitted_on = models.DateTimeField(default=timezone.now)
    discharged_on = models.DateTimeField(null=True, blank=True)
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=40, default="active")
    notes = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=["patient", "admitted_on"])]

    def discharge(self, discharged_on=None):
        self.discharged_on = discharged_on or timezone.now()
        self.status = "discharged"
        self.save()

    def __str__(self):
        return f"Admission {self.patient} on {self.admitted_on.date()}"


# Appointment system++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
class AppointmentType(models.TextChoices):
    CONSULTATION = "consultation", "Consultation"
    FOLLOWUP = "followup", "Follow-up"
    SURGERY = "surgery", "Surgery"
    TELEMED = "telemed", "Telemedicine"


class Appointment(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="appointments")
    requested_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    provider = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.SET_NULL, related_name="appointments")
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    type = models.CharField(max_length=32, choices=AppointmentType.choices, default=AppointmentType.CONSULTATION)
    status = models.CharField(max_length=32, default="scheduled")
    reason = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=["provider", "start_datetime"])]
        ordering = ["-start_datetime"]

    def __str__(self):
        return f"Appt {self.patient} with {self.provider} on {self.start_datetime}"



# Electronic Medical Record (EMR)=================================================================
class Encounter(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="encounters")
    provider = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.SET_NULL)
    appointment = models.ForeignKey(Appointment, null=True, blank=True, on_delete=models.SET_NULL)
    encounter_type = models.CharField(max_length=64, default="visit")
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)
    chief_complaint = models.TextField(blank=True)
    diagnosis = models.JSONField(default=list, blank=True)  # structured diagnoses
    procedures = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=["patient", "started_at"])]

    def close(self):
        self.ended_at = timezone.now()
        self.save()

    def __str__(self):
        return f"Encounter {self.patient} @ {self.started_at}"


class VitalSign(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete=models.CASCADE, related_name="vitals")
    name = models.CharField(max_length=64)
    value = models.CharField(max_length=64)
    units = models.CharField(max_length=32, blank=True)
    recorded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-recorded_at"]

    def __str__(self):
        return f"{self.name}: {self.value} {self.units}"


class ClinicalNote(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete=models.CASCADE, related_name="clinical_notes")
    author = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    signed = models.BooleanField(default=False)
    signed_at = models.DateTimeField(null=True, blank=True)

    def sign(self):
        self.signed = True
        self.signed_at = timezone.now()
        self.save()

    def __str__(self):
        return f"Note by {self.author} - {self.title}".strip()



# Orders, Prescriptions & Pharmacy++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
class Medication(UUIDModel, TimeStampedModel, SoftDeleteModel):
    name = models.CharField(max_length=255)
    brand = models.CharField(max_length=255, blank=True)
    code = models.CharField(max_length=128, blank=True)
    description = models.TextField(blank=True)
    unit = models.CharField(max_length=32, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=["name"])]

    def __str__(self):
        return self.name


class Prescription(UUIDModel, TimeStampedModel):
    encounter = models.ForeignKey(Encounter, on_delete=models.CASCADE, related_name="prescriptions")
    prescribed_by = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.SET_NULL)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="prescriptions")
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=32, default="active")

    def __str__(self):
        return f"Rx {self.id} for {self.patient}"


class PrescriptionItem(models.Model):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="items")
    medication = models.ForeignKey(Medication, on_delete=models.PROTECT)
    dose = models.CharField(max_length=128, blank=True)
    frequency = models.CharField(max_length=128, blank=True)
    duration_days = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)

    def __str__(self):
        return f"{self.medication} x {self.quantity}"


# Pharmacy inventory + transactions (simple)
class Supplier(UUIDModel, TimeStampedModel):
    name = models.CharField(max_length=255)
    contact = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name


class InventoryItem(UUIDModel, TimeStampedModel):
    medication = models.ForeignKey(Medication, on_delete=models.CASCADE, related_name="inventory_items")
    lot_number = models.CharField(max_length=128, blank=True)
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    reorder_level = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    expiry_date = models.DateField(null=True, blank=True)
    supplier = models.ForeignKey(Supplier, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        indexes = [models.Index(fields=["medication"])]

    def __str__(self):
        return f"{self.medication} - {self.quantity}"


# ----------------
# Lab & Radiology
# ----------------
class LabTestCatalog(UUIDModel, TimeStampedModel, SoftDeleteModel):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    specimen = models.CharField(max_length=255, blank=True)
    method = models.CharField(max_length=255, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.code} - {self.name}"


class LabOrder(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="lab_orders")
    ordered_by = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.SET_NULL)
    tests = models.ManyToManyField(LabTestCatalog, through="LabOrderItem")
    status = models.CharField(max_length=64, default="requested")
    collected_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"LabOrder {self.id} for {self.patient}"


class LabOrderItem(models.Model):
    lab_order = models.ForeignKey(LabOrder, on_delete=models.CASCADE)
    test = models.ForeignKey(LabTestCatalog, on_delete=models.CASCADE)
    result = models.JSONField(default=dict, blank=True)
    performed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("lab_order", "test")

    def __str__(self):
        return f"{self.lab_order} - {self.test.name}"




# Billing & Finance++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
class InsuranceProvider(UUIDModel, TimeStampedModel):
    name = models.CharField(max_length=255)
    contact = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name


class InsurancePolicy(UUIDModel, TimeStampedModel):
    provider = models.ForeignKey(InsuranceProvider, on_delete=models.CASCADE, related_name="policies")
    policy_number = models.CharField(max_length=128)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="policies")
    coverage = models.JSONField(default=dict, blank=True)  # structure for covered items, limits
    valid_from = models.DateField(null=True, blank=True)
    valid_to = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ("provider", "policy_number")

    def __str__(self):
        return f"{self.policy_number} - {self.patient}"


class Invoice(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="invoices")
    issued_by = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.SET_NULL)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=32, default="unpaid")
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def record_payment(self, amount, method=None, reference=None):
        from decimal import Decimal
        amount = Decimal(amount)
        with transaction.atomic():
            self.paid_amount += amount
            if self.paid_amount >= self.total_amount:
                self.status = "paid"
            self.save()
            Payment.objects.create(invoice=self, amount=amount, method=method or "cash", reference=reference)

    def __str__(self):
        return f"Invoice {self.id} - {self.patient} - {self.total_amount}"


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    description = models.CharField(max_length=512)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    @property
    def line_total(self):
        return self.quantity * self.unit_price


class Payment(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=64)
    reference = models.CharField(max_length=255, blank=True)
    paid_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Payment {self.amount} for {self.invoice}"




# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# +++++++++++++++++++ End of models. Consider splitting up +++++++++++++++++++++++++
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

