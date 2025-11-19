from rest_framework import viewsets
from .serializers import *
from rest_framework.permissions import IsAuthenticated
from core_app.views import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.response import Response
from core_app.serializers import PatientEncounterSerializer
from pharmacy.serializers  import PrescriptionSerializer


# Create your views here.(EMR ViewSets)---------------------------
class EncounterViewSet(viewsets.ModelViewSet):
    queryset= Encounter.objects.all()
    permission_classes= [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['patient', 'provider', 'encounter_type']
    seach_fields = ['patient__first_name', 'patient__last_name', 'chief_complaint']
    ordering_fields = ['started_at', 'ended_at']


    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PatientEncounterSerializer
        elif self.action == 'list':
            return EncounterListSerializer
        return EncounterSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(patient__organization=self.request.user.staff_profile.organization)
        return queryset
    

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        encounter = self.get_object()
        encounter.close()
        serializer = self.get_serializer(encounter)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def prescriptions(self, request, pk=None):
        encounter = self.get_object()
        prescriptions = encounter.prescriptions.all()
        serializer = PrescriptionSerializer(prescriptions, many= True)
        return Response(serializer.data)

class VitalSignViewSet(viewsets.ModelViewSet):
    queryset = VitalSign.objects.all()
    serializer_class = VitalSignSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['encounter', 'name']
    ordering_fields = ['recorded_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(encounter__patient__organization=self.request.user.staff_profile.organization)
        return queryset
    

class ClinicalNoteViewSet(viewsets.ModelViewSet):
    queryset = ClinicalNote.objects.all()
    serializer_class = ClinicalNoteSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['encounter', 'author', 'signed']
    search_fields = ['title', 'content']
    ordering_fields = ['created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(encounter__patient__organization=self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True, methods=['post'])
    def sign(self, request, pk = None):
        clinical_note = self.get_object()
        clinical_note.sign()
        serializer = self.get_serializer(clinical_note)
        return Response(serializer.data)