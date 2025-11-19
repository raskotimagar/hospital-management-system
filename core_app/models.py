from django.db import models
from uuid import uuid4
from django.contrib.auth import get_user_model


User = get_user_model()

# Create your models here.
class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateField(auto_now=True)

    class Meta:
        abstract = True  # "Dont create a database table for TimeStampedModel itself.
                         # Instead, let other models inherit these fields."

class SoftDeleteModel(models.Model):
    is_active = models.BooleanField(default=True, db_index=True) 
    """ db_index=True, without this index The database must scan every row (slow for large tables).
    then adding db_index=True on is_active tells the database to keep a sorted lookup table internally,
    so it can quickly find all rows where is_active=True.
    speeds up filtering queries like:
    MyModel.objects.filter(is_active=True) """

    def soft_delete(self): # soft deletion — meaning: Instead of actually deleting the record from the database, you just mark it as inactive.
        self.is_active = False # Marks the record as deleted.
        self.save(update_fields=['is_active']) # Updates only the is_active field in the database (efficient save).
        # The object stays in the DB, but logically it’s considered “deleted.”

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)

    class Meta:
        abstract = True




# Misc / Audit--------------------------------------------------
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
    

