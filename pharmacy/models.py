from django.db import models
from core_app.models import UUIDModel, TimeStampedModel, SoftDeleteModel
from django.core.validators import MinValueValidator

# Create your models here.
class Medication(UUIDModel, TimeStampedModel, SoftDeleteModel):
    name = models.CharField(max_length=255)
    brand = models.CharField(max_length=255, blank=True)
    code = models.CharField(max_length=128, blank=True)
    description = models.TextField(blank=True)
    unit = models.CharField(max_length=32, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=['name'])]

    def __str__(self):
        return self.name


class Prescription(UUIDModel, TimeStampedModel):
    encounter = models.ForeignKey('emr.Encounter', on_delete=models.CASCADE, related_name='prescriptions')
    prescribed_by = models.ForeignKey('staff.Staff', on_delete=models.SET_NULL, blank=True, null= True)
    patient = models.ForeignKey('patients.Patient', on_delete=models.CASCADE, related_name='prescriptions')
    notes = models.TextField(blank= True)
    status = models.CharField(max_length=32, default='active')

    def __str__(self):
        return f"Rx {self.id} for {self.patient}"


class PrescriptionItem(models.Model):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name='items')
    medication = models.ForeignKey(Medication, on_delete=models.PROTECT)
    dose = models.CharField(max_length=128, blank=True)
    frequency = models.CharField(max_length=128, blank=True)
    duration_days = models.IntegerField(null=True, blank=True, validators= [MinValueValidator(1)])
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)

    def __str__(self):
        return f"{self.medication} x {self.quantity}"


# Pharmacy inventory + Transaction(Keepin it simple for now)
class Supplier(UUIDModel, TimeStampedModel):
    name = models.CharField(max_length=255)
    contact = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name
    

class InventoryItem(UUIDModel, TimeStampedModel):
    medication = models.ForeignKey(Medication, on_delete=models.CASCADE, related_name='inventory_items')
    lot_number = models.CharField(max_length=128, blank=True)
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    reorder_level =  models.DecimalField(max_digits=12, decimal_places=2, default=0)
    expiry_date = models.DateField(blank=True, null= True)
    supplier = models.ForeignKey(Supplier, null=True,blank=True, on_delete=models.SET_NULL)

    class Meta:
        indexes = [models.Index(fields=['medication'])]

    def __str__(self):
        return f"{self.medication} - {self.quantity}"
    
