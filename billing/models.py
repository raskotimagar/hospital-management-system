from django.db import models, transaction
from core_app.models import UUIDModel, TimeStampedModel
from django.utils import timezone


# Billing & Finance---------------------------------------------
# Create your models here.
class InsuranceProvider(UUIDModel, TimeStampedModel):
    name = models.CharField(max_length=255)
    contact = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name
    

class InsurancePolicy(UUIDModel, TimeStampedModel):
    provider = models.ForeignKey(InsuranceProvider, on_delete=models.CASCADE, related_name='policies')
    policy_number = models.CharField(max_length=128)
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name='policies')
    coverage  = models.JSONField(default=dict, blank=True) # structure for covered items, limits
    valid_from = models.DateField(null=True, blank=True)
    valid_to = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ['provider', 'policy_number']

    def __str__(self):
        return f"{self.policy_number} - {self.patient}"
    

class Invoice(UUIDModel, TimeStampedModel):
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="invoices")
    issued_by = models.ForeignKey("staff.Staff", on_delete=models.SET_NULL, null=True, blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=32, default='unpaid')
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-created_at']

    def record_payment(self, amount, method = None, reference = None):
        from decimal import Decimal
        amount = Decimal(amount)
        with transaction.atomic():
            self.paid_amount += amount
            if self.paid_amount >= self.total_amount:
                self.status = "paid"

                self.save()
                Payment.objects.create(Invoice=self, amount=amount, method=method or "cash", reference = reference)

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
    



