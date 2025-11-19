from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated, BasePermission
from . models import *
from .serializers import AuditLogSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters


# Create your views here.

# Custom Permissions -------------------------------
class IsAdminUser(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_staff
    
class IsDoctor(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'staff_profile') and request.user.staff_profile.doctor_profile.exists()

class IsClinicalStaff(BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'staff_profile') and request.user.staff_profile.is_clinical

class IsPatientOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        # for patient-related objects, check if the user is staff or the patient themselves
        if hasattr(request.user, 'staff_profile'):
            return True
        # If the user is patient (You might have a PatientUser model), check ownership
        return False
    

class OrganizationBasedPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Admin user can access all
        if request.user.is_staff:
            return True
        
        # Staff users can access their organization's data
        if hasattr(request.user, 'staff_profile'):
            return True
        
        return False
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        
        # Check if object belongs to user's organization
        if hasattr(request.user, 'staff_profile'):
            user_org = request.user.staff_profile.organization
            if hasattr(obj, 'organization'):
                return obj.organization == user_org
            elif hasattr(obj, 'patient'):
                return obj.patient.organization == user_org
            elif hasattr(obj, 'staff'):
                return obj.staff.organization == user_org
            
        return False


# Audit ViewSets-------------------------------------
class AuditLogViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'model', 'action']
    ordering_fields = ['timestamp']







