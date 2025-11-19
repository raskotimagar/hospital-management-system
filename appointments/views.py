from rest_framework import viewsets
from .serializers import *
from rest_framework.permissions import IsAuthenticated
from core_app.views import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone



# Create your views here.(Appointment ViewSets)-----------------------------------

class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['patient', 'provider', 'type', 'status', 'organization']
    search_fields = ['patient__first_name', 'patient__last_name', 'provider__user__first_name',
                      'provider__user__last_name']
    ordering_fields = ['start_datetime', 'end_datetime', 'created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return AppointmentListSerializer
        return AppointmentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(organization=self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = 'cancelled'
        appointment.save()
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def compelete(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = 'completed'
        appointment.save()
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def upcoming(self, request, pk=None):
        upcoming_appointments = self.get_object().filter(
                                    start_datetime__gte=timezone.now(),
                                    status='scheduled'
                                )[:50]  # Limit to 50 results
        serializer = AppointmentListSerializer(upcoming_appointments, many= True)
        return Response(serializer.data)
    

    @action(detail=True, methods=['post'])
    def today(self, request, pk=None):
        today = timezone.now().date()
        today_appointments = self.get_object().filter(
                                    start_datetime__gte=today,
                                    status='scheduled'
                                )
        serializer = AppointmentListSerializer(today_appointments, many= True)
        return Response(serializer.data)