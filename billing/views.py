from rest_framework import viewsets
from .serializers import *
from rest_framework.permissions import IsAuthenticated
from core_app.views import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.response import Response
from core_app.serializers import InvoiceCreateSerializer

# Create your views here.(Biliing ViewSEts)-----------------------

class InsuranceProviderViewSet(viewsets.ModelViewSet):
    queryset = InsuranceProvider.objects.all()
    serializer_class = InsuranceProviderSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']


class InsurancePolicyViewSet(viewsets.ModelViewSet):
    queryset = InsurancePolicy.objects.all()
    serializer_class = InsurancePolicySerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['provider', 'patient']
    ordering_fields = ['valid_from', 'valid_to']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(patient__organization=self.request.user.staff_profile.organization)
        return queryset
    

class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['patient', 'status']
    ordering_fields = ['created_at', 'total_amount']

    def get_serializer_class(self):
        if self.action == 'create':
            return InvoiceCreateSerializer
        return InvoiceSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(patient__organization=self.request.user.staff_profile.organization)
        return queryset

    @action(detail=True, methods=['post'])
    def record_payment(self, request, pk=None):
        invoice = self.get_object()
        amount = request.data.get('amount')
        method = request.data.get('method', 'cash')
        reference = request.data.get('reference', '')

        invoice.record_payment(amount, method, reference)
        serializer = self.get_serializer(invoice)
        return Response(serializer.data)
    

    @action(detail=False, methods=['get'])
    def overdue(self, request):
        overdue_invoices = self.get_queryset().filter(
                                status='unpaid',
                                created_at__lt=timezone.now() - timedelta(days=30)
                            )
        serializer = InvoiceSerializer(overdue_invoices, many=True)
        return Response(serializer.data)
    

class InvoiceItemViewSet(viewsets.ModelViewSet):
    queryset = InvoiceItem.objects.all()
    serializer_class = InvoiceItemSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['invoice', 'method']
    ordering_fields = ['paid_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(invoice__patient__organization=self.request.user.staff_profile.organization)
        return queryset
    


