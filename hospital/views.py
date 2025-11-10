from django.shortcuts import render
from django.db import models
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Patient, Doctor, Appointment, MedicalRecord, Bill
from .serializers import *


# Create your views here.
class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all().order_by('-created_at')
    serializer_class = PatientSerializer

    @action(detail=False, methods=['get'])
    def search(self, request):
        query = request.GET.get('q', '')
        patients = Patient.objects.filter(
            models.Q(first_name__icontains=query) |
            models.Q(last_name__icontains=query) |
            models.Q(phone_number__icontains=query) |
            models.Q(patient_id__icontains=query) 
        )
        serializer = self.get_serializer(patients, many=True)
        return Response(serializer.data)
    
class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer

class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all().order_by('-appointment_date', '-appointment_time')
    serializer_class = AppointmentSerializer

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = 'completed'
        appointment.save()

        # Auto create medical record if it doesn't exit
        MedicalRecord.objects.get_or_create(
            appointment = appointment,
            defaults={
                'symptoms': 'To be filled by  doctor',
                'diagnosis': 'To be filled by docotr'
            }
        )

        # Auto create bill if it doesn't exit
        Bill.objects.get_or_create(
            appointment = appointment,
            defaults={
                'consultation_fee':appointment.doctor.appointment_fee,
                'total_amount': appointment.doctor.appintment_fee
            }
        )

        return Response({'status': 'Appointment completed'})
    
    @action(detail= False, methods=['get'])
    def today(self, request):
        from django.utils import timezone
        today = timezone.now().date()
        appointments = Appointment.objects.filter(appointment_date = today)
        serializer = self.get_serializer(appointments, many= True)
        return Response(serializer.data)
    

class MedicalRecordViewSet(viewsets.ModelViewSet):
    queryset = MedicalRecord.objects.all()
    serializer_class = MedicalRecordSerializer

    def get_queryset(self):
        queryset = MedicalRecord.objects.all()
        appointment_id = self.request.query_params.get('appointment_id')
        if appointment_id:
            queryset = queryset.filter(appointment_id = appointment_id)
        return queryset
    

class BillViewSet(viewsets.ModelViewSet):
    queryset = Bill.objects.all().order_by('-created_at')
    serializer_class = BillSerializer

    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        from django.utils import timezone
        bill = self.get_object()
        bill.status = 'paid'
        bill.paid_at = timezone.now()
        bill.save()

        return Response({'status': 'Bill marked as paid'})