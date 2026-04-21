from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator


class User(AbstractUser):
    """
    Custom User model to handle both regular Users and Admins.
    """
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('USER', 'User'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='USER')
    name = models.CharField(max_length=255)  # [cite: 52, 64]
    created_at = models.DateTimeField(auto_now_add=True)  # [cite: 53, 65]
    updated_at = models.DateTimeField(auto_now=True)  # [cite: 54, 66]

    def __str__(self):
        return f"{self.username} ({self.role})"


class Locker(models.Model):
    """
    Represents the physical storage units.
    """
    STATUS_CHOICES = (
        ('AVAILABLE', 'Available'),
        ('OCCUPIED', 'Occupied'),
        ('DEACTIVATED', 'Deactivated'),
    )

    locker_number = models.CharField(max_length=50, unique=True)  # [cite: 57]
    location = models.CharField(max_length=255)  # [cite: 58]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE'
    )  # [cite: 59]
    created_at = models.DateTimeField(auto_now_add=True)  # [cite: 60]
    updated_at = models.DateTimeField(auto_now=True)  # [cite: 61]

    def __str__(self):
        return f"Locker {self.locker_number} - {self.status}"


class Reservation(models.Model):
    """
    Handles the booking logic between Users and Lockers.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    locker = models.ForeignKey(
        Locker,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    reserved_at = models.DateTimeField(auto_now_add=True)
    released_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        # Optimization for querying active bookings
        indexes = [
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.user.username} reserved {self.locker.locker_number}"