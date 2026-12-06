from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UploadedFile, ClientNotification

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_active', 'created_at')
    list_filter = ('user_type', 'is_active', 'created_at')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-created_at',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('user_type', 'phone_number', 'created_by')}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('user_type', 'phone_number', 'email', 'first_name', 'last_name')}),
    )

@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    list_display = ('file', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('file',)

@admin.register(ClientNotification)
class ClientNotificationAdmin(admin.ModelAdmin):
    list_display = ('client_name', 'phone_number', 'vehicle_type', 'vehicle_brand', 'vehicle_plate', 'expiration_date', 'notification_type', 'time_sent', 'days_until_expiry')
    list_filter = ('notification_type', 'time_sent', 'expiration_date')
    search_fields = ('client_name', 'phone_number', 'vehicle_plate')
