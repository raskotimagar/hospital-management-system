from rest_framework import serializers
from .models import Medication, Prescription, PrescriptionItem, Supplier, InventoryItem


# Pharmacy serializers -------------------------------------------------
class MedicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medication
        fields = "__all__"
        read_only_fields = ('id', 'updated_at', 'created_at')


class PrescriptionItemSerializer(serializers.ModelSerializer):
    medication_name = serializers.CharField(source = 'medication.name', read_only = True)
    medication_details = serializers.CharField(source = 'medication', read_only = True)

    class Meta:
        model = PrescriptionItem
        fields = '__all__'


class PrescriptionSerializer(serializers.ModelSerializer):
    encounter_details = serializers.CharField(source = 'encounter', read_only = True)
    prescribed_by_name = serializers.CharField(source = 'prescribed_by.user.get_full_name', read_only = True,
                                               allow_null = True)
    patient = serializers.CharField(source = 'patient.__str__', read_only = True)
    items = PrescriptionItemSerializer(many=True, read_only=True)

    class Meta:
        model = Prescription
        fields = "__all__"
        read_only_fields = ('id', 'updated_at', 'created_at')


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"
        read_only_fields = ('id', 'updated_at', 'created_at')


class InventoryItemSerializer(serializers.ModelSerializer):
    medication_name = serializers.CharField(source = 'medication.name', read_only = True)
    supplier_name = serializers.CharField(source = 'supplier.name', read_only = True,allow_null = True)
    is_expired = serializers.SerializerMethodField()

    class Meta:
        model = InventoryItem
        fields = "__all__"
        read_only_fields = ('id', 'updated_at', 'created_at')

    def get_is_expired(self,obj): # Pythonic version/ Short
        from django.utils import timezone
        if obj.expiry_date:
            return obj.expiry_date < timezone.now().date()  # here if this conditon met , True
        return False
    
    # def get_is_expired(self,obj): # The explict version/ Long
    #     from django.utils import timezone
    #     if obj.expiry_date:
    #         if obj.expiry_date < timezone.now().date():
    #             return True
    #         else:
    #             return False
    #     else:
    #        return False
        
