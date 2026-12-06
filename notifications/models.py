from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class User(AbstractUser):
    USER_TYPE_CHOICES = [
        ('EMPLOYEE', 'Employee'),
        ('ADMIN', 'Admin'),
    ]
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='EMPLOYEE')
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Remove the created_by field to avoid recursion issues
    # created_by = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='created_users')
    
    def is_admin(self):
        return self.user_type == 'ADMIN'
    
    def is_employee(self):
        return self.user_type == 'EMPLOYEE'

class UploadedFile(models.Model):
    file = models.FileField(upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.file.name} ({self.uploaded_at})"

class ClientNotification(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('SMS', 'SMS'),
        ('CALL', 'Call'),
    ]
    client_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    vehicle_type = models.CharField(max_length=50)
    vehicle_brand = models.CharField(max_length=100)
    vehicle_plate = models.CharField(max_length=50)
    expiration_date = models.DateField()
    notification_type = models.CharField(max_length=10, choices=NOTIFICATION_TYPE_CHOICES)
    time_sent = models.DateTimeField(auto_now_add=True)
    days_until_expiry = models.IntegerField()
    excel_file = models.ForeignKey(UploadedFile, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.client_name} - {self.notification_type} - {self.time_sent}"