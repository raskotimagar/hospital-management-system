from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name ='billing'

router = DefaultRouter()

# Billing---------------------------------------------------------------
router.register(r'insurance-providers', views.InsuranceProviderViewSet)
router.register(r'insurance-policies', views.InsurancePolicyViewSet)
router.register(r'invoices', views.InvoiceViewSet)
router.register(r'invoice-items', views.InvoiceItemViewSet)
router.register(r'payments', views.PaymentViewSet)


urlpatterns = [
    path('', include(router.urls)),
]