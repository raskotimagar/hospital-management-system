from django.shortcuts import render
from  rest_framework import viewsets, status
from . models import *
from . serializers import *
from  core_app.views import *
from rest_framework.permissions import IsAuthenticated
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from appointments.serializers import AppointmentListSerializer, AppointmentSerializer

# Create Staff & HR viewsets here.

class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated,  IsAdminUser]


class StaffViewSet(viewsets.ModelViewSet):
    queryset = Staff.objects.filter(is_active = True)
    permission_classes = [IsAuthenticated, OrganizationBasedPermission ]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['department', 'is_clinical', 'organization']
    search_fields = ['user__first_name', 'user__last_name', 'staff_code', 'title']
    ordering_fields = ['user__last_name', 'user__first_name', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return StaffDetailSerializer
        return StaffSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile') and not self.request.user.is_staff:
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True , methods=['get'])
    def schedule(self, request, pk=None):
        staff = self.get_object()
        start_date =request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        schedules = staff.schedules.all()
        if start_date:
            schedules = schedules.filter(date__gte = start_date)
        if end_date:
            schedules = schedules.filter(date__lte = end_date)

        serializer = StaffScheduleSerializer(schedules, many= True)
        return Response(serializer.data)
    
    @action(detail=True , methods=['get'])
    def appointments(self, request, pk=None):
        staff = self.get_object()
        appointments = staff.appointments.all()
        serializer = AppointmentListSerializer(appointments, many= True)
        return Response(serializer.data)
    

class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.filter(is_active=True)
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['department', 'specialization', 'is_consultant']
    search_fields = ['staff__user__first_name', 'staff__user__last_name', 'specialization',
                     'license_number']
    ordering_fields = ['staff__user__last_name', 'rating', 'years_of_experience']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile') and not self.request.user.is_staff:
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True, methods=['get'])
    def available_slots(self, request, pk=None):
        doctor = self.get_object()
        date = request.query_params.get('date')
        if not date:
            return Response({'error': 'Date parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Yo, this is simplified implementation - you'd wnat to integrate with a proper scheduling system

        available_slots = self.calculate_available_slots(doctor, date)
        return Response(available_slots)
    
    def calculate_available_slots(self, doctor, date):
        # Implement your slot calculation logic here
        # This is a placeholder implementation

        return{
            'doctor': doctor.full_name,
            'date': date,
            'available_slots': ['09:00', '10:00', '11:00', '14:00', '15:00']
        }
    
class ShiftViewSet(viewsets.ModelViewSet):
    queryset = Shift.objects.all()
    serializer_class = ShiftSerializer
    permission_classes = [ IsAuthenticated, OrganizationBasedPermission]

    def get_queryset(self):
        queryset = super().get_queryser()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
    

class StaffSchedleViewSet(viewsets.ModelViewSet):
    queryset = StaffSchedule.objects.all()
    serializer_class = StaffScheduleSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend,  filters.OrderingFilter]
    filterset_fields = ['staff', 'shift', 'date']
    ordering_fields = ['date', 'staff__user__last_name']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile') and not self.request.user.is_staff:
            return queryset.filter(organization = self.request.user.staff_profile.organization)
        return queryset
    
