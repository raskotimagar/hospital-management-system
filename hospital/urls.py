from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .import views

router = DefaultRouter()
router.register(r'patients', views.PatientViewSet)
router.register(r'doctors', views.DoctorViewSet)
router.register(r'appointments', views.AppointmentViewSet)
router.register(r'medical-records', views.MedicalRecordViewSet)
router.register(r'bills', views.BillViewSet)

urlpatterns = [
    path('', include(router.urls)),
]