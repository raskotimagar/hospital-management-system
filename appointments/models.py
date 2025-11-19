from django.db import models
from core_app.models import UUIDModel, TimeStampedModel


# Create your models here.
class AppointmentType(models.TextChoices):
    CONSULTATION = "consultation", "Consultation"
    FOLLOWUP = "followup", "Follow-p"
    SURGERY = "surgery", "Surgery"
    TELEMED = "telemed", "Telemedicine"


class Appointment(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey("organization.Organization", on_delete= models.CASCADE)
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="appointments")
    requested_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, blank=True, null=True)
    provider = models.ForeignKey("staff.Staff", on_delete=models.SET_NULL, null= True, blank= True,
                                 related_name='appointments')
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    type = models.CharField(max_length=32, choices=AppointmentType.choices, default=AppointmentType.CONSULTATION)
    status = models.CharField(max_length=32, default="scheduled")
    reason = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-start_datetime']
        indexes = [models.Index(fields=['provider', 'start_datetime'])]

    def __str__(self):
        return f"Appt {self.patient} with {self.provider} on {self.start_datetime}"
