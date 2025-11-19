from django.db import models
from core_app.models import UUIDModel, TimeStampedModel
from django.utils import timezone


# Create your models here.
class Encounter(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey("patients.Patient", on_delete=models.Case, related_name='encounters')
    provider = models.ForeignKey("staff.Staff", on_delete=models.SET_NULL, blank=True, null=True)
    appointment  = models.ForeignKey("appointments.Appointment", on_delete=models.SET_NULL, blank=True, null=True)
    encounter_type = models.CharField(max_length=64, default="visit")
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(blank=True, null= True)
    chief_complaint = models.TextField(blank=True)
    diagnosis = models.JSONField(default=list, blank=True) # Structured diagnoses
    procedures = models.JSONField(default=list, blank=True)
    notes  = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=['patient', 'started_at'])]

    def close(self):
        self.ended_at = timezone.now()
        self.save()

    def __str__(self):
        return f"Encounter {self.patient} @ {self.started_at}"
    

class VitalSign(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete= models.CASCADE, related_name='vitals')
    name = models.CharField(max_length=64)
    type = models.CharField(max_length=64)
    value = models.CharField(max_length=64)
    units = models.CharField(max_length=32, blank= True)
    recorded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-recorded_at']

    def __str__(self):
        return f"{self.name}: {self.value} {self.units} "


class ClinicalNote(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete=models.CASCADE, related_name='clinical_notes')
    author = models.ForeignKey('staff.Staff', on_delete=models.SET_NULL, null= True, blank= True)
    title = models.CharField(max_length=255, blank= True)
    content = models.TextField()
    signed = models.BooleanField(default=False)
    signed_at = models.DateTimeField(null=True, blank=True)

    def sign(self):
        self.signed = True
        self.signed_at = timezone.now()
        self.save()

    def __str__(self):
        return f"Note by {self.author} - {self.title}".strip()
    
