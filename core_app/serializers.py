from rest_framework import serializers
from pharmacy.serializers import PrescriptionSerializer
from emr.serializers import ClinicalNoteSerializer, VitalSignSerializer
from  emr.models import Encounter
from patients.serializers import PatientSerializer
from appointments.models import Appointment
from pharmacy.serializers import PrescriptionItemSerializer
from pharmacy.models import Prescription, PrescriptionItem
from django.db import transaction
from billing.serializers import InvoiceItemSerializer
from billing.models import Invoice, InvoiceItem
from laboratory.models import LabOrder, LabTestCatalog, LabOrderItem
from .models import AuditLog



# Specialized serializers for nested representation--------------------------------

class PatientEncounterSerializer(serializers.ModelSerializer):
    """Serializer for patient encounter with prescription and notes"""

    prescription =  PrescriptionSerializer(many=True, read_only=True)
    clinical_notes= ClinicalNoteSerializer(many=True, read_only=True)
    vital_signs = VitalSignSerializer(many=True, read_only=True)
    provider_name =serializers.CharField(source='provider.user.get_full_name', read_only=True,
                                          allow_null=True)

    class Meta:
        model = Encounter
        fields = '__all__'


class DoctorAppointmentSerializer(serializers.ModelSerializer):
    """Serializer for doctor's appointments with patient details """ 
    patient_details = PatientSerializer(source='patient', read_only=True)
    encounter_exists = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = '__all__'

    def get_encounter_exists(self,obj):
        return hasattr(obj, 'encounter') and obj.encounter is None
        
        # “First check if the appointment has an encounter attribute.
        # If yes, check if that encounter is None.
        # Return True only if BOTH are true.”

        #This avoids errors like:
            # AttributeError: 'Appointment' object has no attribute 'encounter'




# Write/Update serializers for complex operations--------------------------------
class PrescriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating prescriptions with items"""
    items = PrescriptionItemSerializer(many= True)

    class Meta:
        model = Prescription
        fields = '__all__'

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        with transaction.atomic():
            prescription = Prescription.objects.create(**validated_data)
            for item_data in items_data:
                PrescriptionItem.objects.create(prescription=prescription, **item_data)

        return prescription
    


class InvoiceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating invocies with items """
    items = InvoiceItemSerializer(many= True)

    class Meta:
        model = Invoice
        fields = '__all__'

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        with transaction.atomic():
            invoice = Invoice.objects.create(**validated_data)
            for item_data in items_data:
                InvoiceItem.objects.create(invoice=invoice, **item_data)
        return invoice
    

class LabOrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating lab order with tests"""

    test_ids = serializers.ListField(child=serializers.UUIDField(), write_only = True)

    class Meta:
        model = LabOrder
        fields = '__all__'
        extra_fields = ['test_ids']

    def create(self, validated_data):
        test_ids = validated_data.pop('test_ids')
        with transaction.atomic():
            lab_order = LabOrder.objects.create(**validated_data)
            for test_id in test_ids:
                test = LabTestCatalog.objects.get(id=test_id)
                LabOrderItem.objects.create(lab_order=lab_order, test=test)
        return lab_order





# Audit serializers------------------------------------------------------
class AuditLogSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True, allow_null=True)

    class Meta:
        model = AuditLog
        fields = '__all__'
        read_only_fields = ('timestamp',)


