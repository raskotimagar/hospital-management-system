from django.shortcuts import render
from rest_framework import viewsets, status
from . models import *
from rest_framework.permissions import IsAuthenticated
from core_app.views import OrganizationBasedPermission
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from. serializers import *
from rest_framework.decorators import action
from rest_framework.response import Response
from pharmacy.serializers import PrescriptionSerializer
from organization.serializers import AdmissionSerializer


# Create your views here.
# Patient Viewsets---------------------------------------

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.filter(is_active = True)
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['gender', 'organization']
    search_fields = ['first_name', 'last_name', 'hospital_id', 'phone', 'email']
    ordering_fields = ['last_name', 'first_name', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PatientDetailSerializer
        return PatientSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True,methods=['get'])
    def appointments (self, request, pk=None):
        patient = self.get_object()
        appointments = patient.appointmets.all()
        serializer = AppointmentListSerializer(appointments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def prescriptions(self, request, pk= None):
        patient = self.get_object()
        prescriptions = patient.prescriptions.all()
        serializer = PrescriptionSerializer(prescriptions,many= True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def current_admission(self, request, pk= None):
        patient = self.get_object()
        admission = patient.admissions.filter(status= 'active').first()
        if admission:
            serializer = AdmissionSerializer(admission)
            return Response(serializer.data)
        return Response({'detail': 'No active admission'}, status=status.HTTP_404_NOT_FOUND)

        

class PatientIdentifierViewSet(viewsets.ModelViewSet):
    queryset = PatientIdentifier.objects.all()
    serializer_class = PatientIdentifierSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]