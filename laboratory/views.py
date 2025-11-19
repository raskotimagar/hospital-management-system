from rest_framework import viewsets
from .serializers import *
from rest_framework.permissions import IsAuthenticated
from core_app.views import *
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.response import Response
from core_app.serializers import LabOrderCreateSerializer


# Create your views here.(Lab ViewSets)-------------------------------------

class LabTestCatalogViewSet(viewsets.ModelViewSet):
    queryset = LabTestCatalog.objects.filter(is_active= True)
    serializer_class = LabTestCatalogSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['specimen']
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'price']


class LabOrderViewSet(viewsets.ModelViewSet):
    queryset = LabOrder.objects.all()
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['patient', 'ordered_by', 'status']
    ordering_fields = ['created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return LabOrderCreateSerializer
        return LabOrderSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if hasattr(self.request.user, 'staff_profile'):
            return queryset.filter(patient__organization=self.request.user.staff_profile.organization)
        return queryset
    
    @action(detail=True, methods=['post'])
    def collect_sample(self, request, pk=None):
        lab_order = self.get_object()
        lab_order.collected_at = timezone.now()
        lab_order.status  = 'collected'
        lab_order.save()
        serializer = self.get_serializer(lab_order)
        return Response(serializer.data)
    
    @action(detail= True, methods=['post'])
    def complete(self, request, pk= True):
        lab_order = self.get_object()
        lab_order.status = 'completed'
        lab_order.save()
        serializer = self.get_serializer(lab_order)
        return Response(serializer.data)


class LabOrderItemViewSet(viewsets.ModelViewSet):
    queryset = LabOrderItem.objects.all()
    serializer_class= LabOrderItemSerializer
    permission_classes = [IsAuthenticated, OrganizationBasedPermission]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['lab_order', 'test']