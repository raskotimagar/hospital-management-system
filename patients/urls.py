from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name ='patients'
router = DefaultRouter()

# Patients---------------
router.register(r'patients', views.PatientViewSet)
router.register(r'patient-identifiers', views.PatientIdentifierViewSet)

urlpatterns = [
    path('', include(router.urls))
]