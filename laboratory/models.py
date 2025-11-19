from django.db import models
from core_app.models import UUIDModel, TimeStampedModel, SoftDeleteModel


# Create your models here.
class LabTestCatalog(UUIDModel, TimeStampedModel, SoftDeleteModel):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)
    specimen = models.CharField(max_length=255, blank= True)
    method = models.CharField(max_length=255, blank=True) 
    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.code} - {self.name}"

class LabOrder(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey('patients.Patient', on_delete=models.CASCADE, related_name='lab_orders')
    ordered_by = models.ForeignKey('staff.Staff', on_delete=models.SET_NULL, null=True, blank= True)
    tests = models.ManyToManyField(LabTestCatalog, through='LabOrderItem')
    status = models.CharField(max_length=64, default="requested")
    collected_at = models.DateTimeField(null=True, blank= True)

    def __str__(self):
        return f"LabOrder {self.id} for {self.patient}"

class LabOrderItem(models.Model):
    lab_order = models.ForeignKey(LabOrder,on_delete=models.CASCADE)
    test = models.ForeignKey(LabTestCatalog, on_delete=models.CASCADE)
    result = models.JSONField(default=dict, blank=True)
    performed_at = models.DateTimeField(null=True, blank= True)

    class Meta:
        unique_together = ("lab_order", "test")

    def __str__(self):
        return f"{self.lab_order} - {self.test.name}"