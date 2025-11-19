from rest_framework import serializers
from .models import Encounter, VitalSign, ClinicalNote


# EMR serializers ----------------------------------------
class EncounterSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source = 'patient.__str__', read_only = True)
    provider_name = serializers.CharField(source = 'provider.user.get_full_name', read_only = True,
                                          allow_null = True)
    appointment_details = serializers.CharField(source = 'appointment', read_only = True)

    class Meta:
        model = Encounter
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class EncounterListSerializer(serializers.ModelSerializer):
    """ Lightweight serializer for encounter lists"""
    
    patient_name = serializers.CharField(source = 'patient.__str__', read_only = True)
    provider_name = serializers.CharField(source = 'provider.user.get_full_name', read_only = True,
                                          allow_null = True)
    
    class Meta:
        model = Encounter
        fields = ('id', 'patient', 'patient_name', 'provider', 'provider_name', 
                 'encounter_type', 'started_at', 'ended_at', 'chief_complaint')


class VitalSignSerializer(serializers.ModelSerializer):
    encounter_details = serializers.CharField(source = 'encounter', read_only = True)

    class Meta:
        model = VitalSign
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class ClinicalNoteSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.user.get_full_name', read_only=True,
                                         allow_null=True)
    encounter_details = EncounterListSerializer(source='encounter', read_only=True)

    class Meta:
        model = ClinicalNote
        fields = '__all__'
        read_only_fields = ('signed_at',)   
