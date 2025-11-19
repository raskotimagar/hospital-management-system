from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'appointments'

# appointments urls -------------------------
router = DefaultRouter()
router.register(r'appointments', views.AppointmentViewSet)

urlpatterns = [
            path('', include(router.urls)),
            ]