from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views 

app_name = 'organization'
router = DefaultRouter()

# Organization --------------------------------------
router.register(r'organizations', views.OrganizationViewSet)
router.register(r'departments', views.DepartmentViewSet)

# Wards----------------------------------------------
router.register(r'wards', views.WardViewSet)
router.register(r'beds', views.BedViewSet)
router.register(r'admissions', views.AdmissionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]