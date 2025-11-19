from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views


app_name = 'laboratory'

router = DefaultRouter()

# Lab--------------------------------------------------------
router.register(r'lab-tests', views.LabTestCatalogViewSet)
router.register(r'lab-orders', views.LabOrderViewSet)
router.register(r'lab-order-items', views.LabOrderItemViewSet)

urlpatterns = [
    path('', include(router.urls)),
]