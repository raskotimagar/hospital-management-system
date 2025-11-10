from rest_framework import serializers
from . models import Patient, Doctor, Appointment, MedicalRecord, Bill

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'

class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = '__all__'

class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.__str__', read_only = True)
    doctor_name = serializers.CharField(source= 'doctor.__str__', read_only = True)

    class Meta:
        model = Appointment
        fields = '__all__'

class MedicalRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalRecord
        fields = '__all__'

class BillSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source = 'patient.__str__', read_only= True)
    class Meta:
        model = Bill
        fields = '__all__'