from django.core.cache import cache
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .permissions import IsAdminUserRole
from .serializers import LockerSerializer
from django.db import transaction
from rest_framework import status, generics, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import Locker, Reservation, User
from .serializers import ReservationSerializer, UserSerializer
import structlog

logger = structlog.get_logger(__name__)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    # Allow anyone to register
    permission_classes = []


class AvailableLockerListView(APIView):
    def get(self, request):
        cache_key = "available_lockers"

        # 1. Try to get data from Redis
        cached_data = cache.get(cache_key)

        if cached_data:
            logger.info("cache_hit", key=cache_key)
        else:
            logger.info("cache_miss", key=cache_key)

        if cached_data is not None:  # Check for None, not just truthiness
            return Response(cached_data)

        # 3. If not found, query the database
        lockers = Locker.objects.filter(status='AVAILABLE')
        serializer = LockerSerializer(lockers, many=True)
        data = serializer.data

        # 4. Store the result in Redis with a 60s TTL
        cache.set(cache_key, data, timeout=60)

        return Response(data)


class CreateReservationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        locker_id = request.data.get('locker_id')

        try:
            # We use transaction.atomic and select_for_update to lock the row
            with transaction.atomic():
                logger.info("locker_reservation_attempted", user_id=request.user.id, locker_id=locker_id)
                locker = Locker.objects.select_for_update().get(id=locker_id)

                # Check if it's actually available
                if locker.status != 'AVAILABLE':
                    return Response(
                        {"error": "Locker is no longer available."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # 1. Create the reservation
                reservation = Reservation.objects.create(
                    user=request.user,
                    locker=locker
                )

                # 2. Update locker status
                locker.status = 'OCCUPIED'
                locker.save()

                serializer = ReservationSerializer(reservation)
                return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Locker.DoesNotExist:
            return Response({"error": "Locker not found"}, status=status.HTTP_404_NOT_FOUND)


class ReleaseLockerView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        try:
            # Only allow the user who owns the reservation to release it
            reservation = Reservation.objects.get(id=pk, user=request.user, is_active=True)

            with transaction.atomic():
                # 1. Update Locker status
                locker = reservation.locker
                locker.status = 'AVAILABLE'
                locker.save()

                # 2. Close the reservation
                reservation.is_active = False
                from django.utils import timezone
                reservation.released_at = timezone.now()
                reservation.save()

            return Response({"message": "Locker released successfully."})

        except Reservation.DoesNotExist:
            return Response({"error": "Active reservation not found."}, status=404)


class LockerViewSet(viewsets.ModelViewSet):
    queryset = Locker.objects.all()
    serializer_class = LockerSerializer

    def get_permissions(self):
        # Admin can do anything (POST, PUT, DELETE)
        # Authenticated users can only view (GET)
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUserRole()]
        return [IsAuthenticatedOrReadOnly()]

