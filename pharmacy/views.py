from rest_framework import viewsets
from .serializers import *
from rest_framework.permissions import IsAuthenticated
from core_app.views import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.response import Response
from core_app.serializers import PrescriptionCreateSerializer
from pharmacy.serializers  import PrescriptionSerializer


# Create your views here.(Pharmacy ViewSets)-------------------------------------
class MedicationViewSet(viewsets.ModelViewSet):
    queryset = Medication.objects.filter(is_active = True)
    serializer_class = MedicationSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['brand']
    search_fields = ['name', 'brand', 'code']
    ordering_fields = ['name', 'created_at']


class PrescriptionViewSet(viewsets.ModelViewSet):
    queryset = Prescription.objects.all()
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields =['patient', 'prescribed_by', 'status', 'encounter']
    ordering_fields = ['created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return PrescriptionCreateSerializer
        return PrescriptionSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(patient__organization=self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True, methods=['post'])
    def dispense(self, request, pk= True):
        prescription = self.get_object()
        # Implement dispensing logic here
        prescription.status = 'dispensed'
        prescription.save()
        serializer = self.get_serializer(prescription)
        return Response(serializer.data)
    

class PrescriptionItemViewSet(viewsets.ModelViewSet):
    queryset= PrescriptionItem.objects.all()
    serializer_class = PrescriptionItemSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']


class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.all()
    serializer_class= InventoryItemSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['medication', 'supplier']
    search_fields = ['medication__name', 'lot_number']
    ordering_fields = ['medication__name', 'expiry_date']


    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        low_stock_items = self.get_queryset().filter(
            quantity__lte = models.F('reorder_level')
        )
        serializer = self.get_serializer(low_stock_items, many= True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def expired(self,request):
        expired_items = self.get_queryset().filter(
                            expiry_date__lt=timezone.now().date()
                        )
        serializer = self.get_serializer(expired_items, many=True)
        return Response(serializer.data)