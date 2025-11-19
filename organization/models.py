from django.db import models
from django.contrib.auth import get_user_model
from core_app.models import SoftDeleteModel, TimeStampedModel, UUIDModel
from django.utils import timezone


User = get_user_model()

# Create your models here.
class Organization(TimeStampedModel, SoftDeleteModel, UUIDModel):
    """Hospital or healthcare group."""
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, null=True, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length= 50, blank=True)
    email = models.EmailField(blank=True)
    timezone = models.CharField(max_length=64, default='UTC') # UTC(Coordinated Universal Time)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "hms_organization"
    
    def __str__(self):
        return self.name


class Department(UUIDModel, TimeStampedModel, SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='departments') 
    name = models.CharField(max_length=200)   # without related_name above the default would be somethig like, "department_set"
    code = models.CharField(max_length=50, blank=True, null=True)
    head = models.ForeignKey(User, null=True, blank=True, on_delete= models.SET_NULL, related_name='headed_departments')

    class Meta:
        unique_together = ('organization', 'name')
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.organization.name}"
    

# Wards and Beds
class Ward(UUIDModel, TimeStampedModel, SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='wards')
    name = models.CharField(max_length=120)
    floor = models.CharField(max_length=32, blank= True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['organization', 'name']

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class Bed(UUIDModel, TimeStampedModel):
    ward = models.ForeignKey(Ward, on_delete=models.CASCADE, related_name='beds')
    bed_number = models.CharField(max_length=64)
    is_available = models.BooleanField(default=True)
    metadata = models.JSONField(default = dict, blank= True)

    class Meta:
        unique_together = ["ward", "bed_number"]

    def __str__(self):
        return f"{self.ward.name} - Bed {self.bed_number}"


class Admission(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name='admissions')
    admitted_by = models.ForeignKey("staff.Staff", on_delete=models.SET_NULL, null= True, blank=True)
    ward = models.ForeignKey(Ward, on_delete=models.SET_NULL, null= True, blank= True)
    bed = models.ForeignKey(Bed, on_delete=models.SET_NULL, null= True, blank= True)
    admitted_on = models.DateTimeField(default=timezone.now)
    discharged_on = models.DateTimeField(null=True, blank= True)
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=40, default='active')
    notes = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=['patient', 'admitted_on'])]

    def discharge(self, discharged_on=None):
        self.discharged_on = discharged_on or timezone.now()
        self.status = 'discharged'
        self.save()

    def __str__(self):
        return f"Admission {self.patient} on {self.admitted_on.date()}"