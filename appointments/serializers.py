from rest_framework import serializers
from . models import Appointment


# Appointment serializers
class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source = 'patient.__str__', read_only = True)
    provider_name = serializers.CharField(source = 'provider.user.get_full_name', read_only = True,
                                          allow_null= True)
    organization_name = serializers.CharField(source = 'organization.name', read_only = True)
    requested_by_name = serializers.CharField(source = 'requested_by.get_full_name', read_only = True,
                                              allow_null = True)
    
    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class AppointmentListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for appointment lists"""
    patient_name = serializers.CharField(source = 'patient.__str__', read_only = True)
    provider_name = serializers.CharField(source = 'provider.user.get_full_name', read_only = True,
                                          allow_null= True)
    class Meta:
        model = Appointment
        fields = ('id', 'patient', 'patient_name', 'provider', 'provider_name', 
                 'start_datetime', 'end_datetime', 'type', 'status', 'location')
