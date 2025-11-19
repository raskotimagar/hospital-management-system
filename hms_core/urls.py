"""
URL configuration for hms_core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.reverse import reverse
from django.shortcuts import redirect

@api_view(['GET'])
def api_root(request, format=None):
    return Response({
        'organizations': reverse('organization:organization-list', request=request, format=format),
        'patients': reverse('patients:patient-list', request=request, format=format),
        'staff': reverse('staff:staff-list', request=request, format=format),
        'appointments': reverse('appointments:appointment-list', request=request, format=format),
        'encounters': reverse('emr:encounter-list', request=request, format=format),
        'prescriptions': reverse('pharmacy:prescription-list', request=request, format=format),
        'invoices': reverse('billing:invoice-list', request=request, format=format),
    })



urlpatterns = [
    path('', lambda request: redirect('api/', permanent= False)),
    path('admin/', admin.site.urls),
    path('api/core/', include('core_app.urls', namespace='core')), # Core App
    path('api/organization/', include('organization.urls', namespace='organization')), # Organization
    path('api/patients/', include('patients.urls', namespace='patients')), # Patients
    path('api/staff/', include('staff.urls', namespace='staff')), # Staff
    path('api/appointments/', include('appointments.urls', namespace='appointments')), # Appointments
    path('api/emr/', include('emr.urls', namespace='emr')), # Emr
    path('api/pharmacy/', include('pharmacy.urls', namespace='pharmacy')), # Pharmacy
    path('api/laboratory/', include('laboratory.urls', namespace='laboratory')), # Laboratory
    path('api/billing/', include('billing.urls', namespace='billing')), # Billing
    path('api/auth/', include('rest_framework.urls', namespace='rest_framework')), # Authentication
    path('api/', api_root), # API Root
]
