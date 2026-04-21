from rest_framework import serializers
from .models import User, Locker, Reservation


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'name', 'role', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        # Use create_user to ensure password hashing
        user = User.objects.create_user(**validated_data)
        return user


class LockerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Locker
        fields = ['id', 'locker_number', 'location', 'status', 'created_at', 'updated_at']


class ReservationSerializer(serializers.ModelSerializer):
    # Nested locker details for better frontend readability
    locker_details = LockerSerializer(source='locker', read_only=True)

    class Meta:
        model = Reservation
        fields = ['id', 'user', 'locker', 'locker_details', 'reserved_at', 'released_at', 'is_active']
        read_only_fields = ['user', 'reserved_at', 'released_at', 'is_active']