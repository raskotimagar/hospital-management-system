from rest_framework import serializers
from . models import *
from appointments.serializers import AppointmentListSerializer
from organization.serializers import AdmissionListSerializer


# Patient serializers-----------------------------------
class PatientIdentifierSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientIdentifier
        fields = '__all__'


class PatientSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()
    organization_name = serializers.CharField(source = 'organization.name', read_only = True)
    identifiers_set = PatientIdentifierSerializer(many = True, read_only = True)


    class Meta:
        model = Patient
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'age')


class PatientDetailSerializer(PatientSerializer):
    """ Extend PatientSerializer with related data"""
    recent_appointments = serializers.SerializerMethodField()
    current_admission = serializers.SerializerMethodField()

    def get_recent_appointments(self, obj):
        recent_appts = obj.appointments.all()[:5]
        return AppointmentListSerializer(recent_appts, many= True).data
    
    def get_current_admission(self, obj):
        current_admission = obj.admissions.filter(status ='active').first()
        if current_admission:
            return AdmissionListSerializer(current_admission).data
        return None
