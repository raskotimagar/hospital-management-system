from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'pharmacy'

router = DefaultRouter()
# Pharmacy-----------------------------------------------
router.register(r'medications', views.MedicationViewSet)
router.register(r'prescriptions', views.PrescriptionViewSet)
router.register(r'prescription-items', views.PrescriptionItemViewSet)
router.register(r'suppliers', views.SupplierViewSet)
router.register(r'inventory-items', views.InventoryItemViewSet)

urlpatterns = [
    path('', include(router.urls))
]