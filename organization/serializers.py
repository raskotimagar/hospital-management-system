from rest_framework import serializers
from . models import *


# Organization serializers -----------------------------------------------------------------
class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class DepartmentSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source = 'organization.name', read_only = True)
    head_name = serializers.CharField(source = 'head.get__full_name', read_only = True, allow_null = True) 

    class Meta:
        model = Department
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


# Ward and bed serializers ----------------------------------------------------------------
class WardSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source = 'organization.name', read_only = True)
    bed_count = serializers.SerializerMethodField()
    available_beds = serializers.SerializerMethodField()

    class Meta:
        model = Ward
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_bed_count(self,obj):
        return obj.beds.count()
    
    def get_available_beds(self, obj):
        return obj.beds.filter(is_available = True).count()
    

class BedSerializer(serializers.ModelSerializer):
    ward_name = serializers.CharField(source = 'ward.name', read_only = True)
    organization_name = serializers.CharField(source = 'ward.organization.name', read_only = True)

    class Meta:
        model = Bed
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class AdmissionSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source = 'patient.__str__', read_only = True)
    admitted_by_name = serializers.CharField(source = 'admitted_by.user.get__full_name', read_only= True, allow_null = True)
    ward_name = serializers.CharField(source = 'ward.name', read_only = True, allow_null = True)
    bed_number = serializers.CharField(source = 'bed.bed_number', read_only = True, allow_null = True)

    class Meta:
        model = Admission
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class AdmissionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""
    patient_name = serializers.CharField(source = 'patient.__str__', read_only = True)
    ward_name = serializers.CharField(source = 'ward.name', read_only = True, allow_null = True)

    class Meta:
        model = Admission
        fields = ('id', 'patient','patient_name', 'ward', 'ward_name', 'admitted_on', 'discharged_on', 
                  'status', 'reason')
