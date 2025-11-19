from rest_framework import serializers
from . models import LabTestCatalog, LabOrder, LabOrderItem


# Lab serializers----------------------------------
class LabTestCatalogSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabTestCatalog
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class LabOrderItemSerializer(serializers.ModelSerializer):
    test_name = serializers.CharField(source='test.name', read_only=True)
    test_code = serializers.CharField(source='test.code', read_only=True)
    test_details = LabTestCatalogSerializer(source='test', read_only=True)

    class Meta:
        model = LabOrderItem
        fields = '__all__'



class LabOrderSerializer(serializers.ModelSerializer):
    patient_name =  serializers.CharField(source = 'patient.__str__', read_only = True)
    ordered_by_name =   serializers.CharField(source = 'ordered_by.user.get_full_name', read_only = True,
                                              allow_null = True)
    order_items = LabOrderItemSerializer(source='laborderitem_set', many=True, read_only=True)

    class Meta:
        model = LabOrder
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')









