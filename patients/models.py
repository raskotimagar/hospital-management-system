from django.db import models
from core_app.models import UUIDModel, TimeStampedModel, SoftDeleteModel
from django.utils import timezone


# Create your models here.
class Patient(UUIDModel, TimeStampedModel, SoftDeleteModel):
    class Gender(models.TextChoices):
        MALE = "M", "Male"
        FEMALE = "F", "Female"
        OTHER = "O", "Other"
        UNKNOWN = "U", "Unknown"

    organization = models.ForeignKey("organization.Organization", on_delete=models.CASCADE, related_name='patients')
    hospital_id = models.CharField(max_length=64, db_index= True, unique= True)

    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50, blank= True)
    date_of_birth = models.DateField(null= True, blank= True)
    gender = models.CharField(max_length=1, choices=Gender.choices, default=Gender.UNKNOWN)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank= True)

    emergency_contact = models.JSONField(default=dict, blank=True)
    identifiers = models.JSONField(default=dict, blank=True) #eg. national id, citizenship etc
    metadata = models.JSONField(default=dict, blank= True)

    class Meta:
        ordering = ['last_name', 'first_name']
        indexes = [models.Index(fields=['hospital_id'])]

    def __str__(self):
        return f"{self.hospital_id} - {self.first_name} {self.last_name}".strip()
    
    @property
    def age(self):
        if self.date_of_birth is None:
            return None
        today = timezone.now().date()
        born = self.date_of_birth
        return today.year - born.year - ((today.month, today.day)<(born.month, born.day))# if true 1, if false 0


class PatientIdentifier(UUIDModel, TimeStampedModel, SoftDeleteModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='identifiers_set')
    type = models.CharField(max_length=50)
    value = models.CharField(max_length=255)

    class Meta:
        unique_together = ['value', 'type']
    
    def __str__(self):
        return f"{self.type}: {self.value}"

