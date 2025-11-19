from django.shortcuts import render
from rest_framework import viewsets, status
from.models import Organization
from .serializers import *
from rest_framework.permissions import IsAuthenticated, BasePermission
from core_app.views import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.response import Response


# Create your views here.(Organization ViewSets)---------------------

class OrganizationViewSet(viewsets.ModelViewSet):
    queryset = Organization.objects.filter(is_active= True)
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'created_at']


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.filter(is_active= True)
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['organization', 'head']
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
        


# Ward & Beds ViewSets -----------------------------------------

class WardViewSet(viewsets.ModelViewSet):
    queryset = Ward.objects.filter(is_active = True)
    serializer_class = WardSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['organization', 'floor']
    search_fields = ['name']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(organization= self.request.user.staf_profile.organization)
        return queryset
    
    @action(detail= True, methods=['get'])
    def beds(self, request, pk=None):
        ward = self.get_object()
        beds = ward.beds.all()
        serializer = BedSerializer(beds, many= True)
        return Response(serializer.data)


class BedViewSet(viewsets.ModelViewSet):
    queryset = Bed.objects.all()
    serializer_class = BedSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['ward', 'is_available']
    ordering_fields = ['ward_name', 'bed_number']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
    

class AdmissionViewSet(viewsets.ModelViewSet):
    queryset = Admission.objects.all()
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['patient', 'ward', 'status']
    search_fields = ['patient__first_name', 'patient__last_name', 'patient__hospital_id']
    ordering_fields = ['admitted_on', 'discharged_on']

    def get_serializer_class(self):
        if self.action == 'list':
            return AdmissionListSerializer
        return AdmissionSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True, methods=['post'])
    def discharge(self, request, pk=None):
        admission = self.get_object()
        discharged_on = request.data.get('discharged_on', timezone.now())
        admission.discharge(discharged_on)
        serializer = self.get_serializer(admission)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def active(self,request, pk=True):
        active_admissions = self.get_queryset().filter(status = 'active')
        serializer = AdmissionListSerializer(active_admissions, many= True)
        return Response(serializer.data)

