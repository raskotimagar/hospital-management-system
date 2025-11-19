from django.db import models
from core_app.models import UUIDModel, TimeStampedModel, SoftDeleteModel
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator


User = get_user_model()

# Create your models here.
class Role(models.Model):
    name = models.CharField(max_length=100, unique = True)
    permissions = models.JSONField(default=list, blank= True)

    def __str__(self):
        return self.name

class Staff(UUIDModel, TimeStampedModel, SoftDeleteModel):
    organization = models.ForeignKey("organization.Organization", on_delete=models.CASCADE, related_name='staff')
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    staff_code = models.CharField(max_length=64, unique=True)
    roles = models.ManyToManyField(Role, blank= True, related_name='staff_members')
    department = models.ForeignKey("organization.Department", on_delete=models.SET_NULL, null=True, blank= True, related_name='staff')
    title = models.CharField(max_length=120, blank=True)
    is_clinical = models.BooleanField(default=False)
    qualifications = models.TextField(blank=True)
    work_email = models.EmailField(blank= True)
    phone = models.CharField(max_length=30, blank=True)
    meta_data = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['user__last_name', 'user__first_name']

    def __str__(self):
        return f"{self.staff_code} - {self.user.get_full_name()}"

class Doctor(UUIDModel, TimeStampedModel, SoftDeleteModel):
    staff = models.OneToOneField(Staff, on_delete=models.CASCADE, related_name='doctor_profile')
    department = models.ForeignKey("organization.Department", on_delete=models.SET_NULL, related_name='doctors',blank=True, null=True)
    specialization = models.CharField(max_length=255)
    sub_specialization = models.JSONField(default=list, blank=True)
    license_number = models.CharField(max_length=100, blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    education = models.JSONField(default=list, blank=True, null= True, help_text="List of qualifications, degrees, or certifications")
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    available_days = models.JSONField(default=list, blank=True)
    available_time_slots = models.JSONField(default=list, blank=True, help_text = "List of available time ranges per day.")
    room_number = models.CharField(max_length=50, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0, validators=[MinValueValidator(0)])
    is_consultant = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Dr. {self.staff.user.get_full_name()} - {self.specialization}"
    
    @property
    def full_name(self):
        return f"{self.staff.user.first_name} {self.staff.user.last_name}"


class Shift(models.Model):
    name = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    organization = models.ForeignKey("organization.Organization", on_delete=models.CASCADE, related_name='shifts')

    def __str__(self):
        return f"{self.name} {self.start_time} - {self.end_time}"
    

class StaffSchedule(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='schedules')
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE)
    date = models.DateField()
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['staff', 'shift', 'date']

    def __str__(self):
        return f"{self.staff} - {self.date} - {self.shift.name}"
