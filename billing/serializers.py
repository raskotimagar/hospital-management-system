from rest_framework import serializers
from .models import InsuranceProvider, InsurancePolicy, Invoice, InvoiceItem, Payment


# Billing Serializer------------------------------------

class InsuranceProviderSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceProvider
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class InsurancePolicySerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    patient_name = serializers.CharField(source='patient.__str__', read_only=True)

    class Meta:
        model = InsurancePolicy
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class InvoiceItemSerializer(serializers.ModelSerializer):
    line_total = serializers.ReadOnlyField()
    class Meta:
        model = InvoiceItem
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('paid_at',)


class InvoiceSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.__str__', read_only=True)
    issued_by_name = serializers.CharField(source='issued_by.user.get_full_name', read_only=True, allow_null=True)
    items = InvoiceItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    balance_due = serializers.SerializerMethodField()

    class Meta:
        model = Invoice
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_balance_due(self,obj):
        return obj.total_amount - obj.paid_amount
    


