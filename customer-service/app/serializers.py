from rest_framework import serializers
from .models import Customer, FullName, Address

class FullNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = FullName
        fields = ['first_name', 'middle_name', 'last_name']

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'house_number_street', 'ward', 'district', 'city', 'is_default']

class CustomerSerializer(serializers.ModelSerializer):
    full_name = FullNameSerializer()
    addresses = AddressSerializer(many=True, read_only=True)

    class Meta:
        model = Customer
        fields = ['id', 'username', 'email', 'password', 'full_name', 'addresses']

    def create(self, validated_data):
        # Tách dữ liệu FullName ra để tạo trước
        full_name_data = validated_data.pop('full_name')
        full_name = FullName.objects.create(**full_name_data)
        
        # Tạo Customer và gán FullName vào
        customer = Customer.objects.create(full_name=full_name, **validated_data)
        return customer