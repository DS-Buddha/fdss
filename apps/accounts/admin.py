"""
Django admin configuration for accounts app
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, Role, Organization, AuditLog, UserSession


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'jurisdiction', 'is_active', 'created_at']
    list_filter = ['type', 'is_active', 'created_at']
    search_fields = ['name', 'jurisdiction']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'type', 'jurisdiction')
        }),
        ('Hierarchy', {
            'fields': ('parent_organization',)
        }),
        ('Contact Information', {
            'fields': ('contact_info',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Role Information', {
            'fields': ('id', 'name', 'description')
        }),
        ('Permissions', {
            'fields': ('permissions',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'get_full_name', 'role', 'organization', 'is_active', 'is_staff', 'mfa_status']
    list_filter = ['is_active', 'is_staff', 'is_superuser', 'mfa_enabled', 'role', 'organization', 'date_joined']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-date_joined']
    readonly_fields = ['id', 'date_joined', 'last_login', 'created_at', 'updated_at']

    fieldsets = (
        ('Authentication', {
            'fields': ('id', 'email', 'username', 'password')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'phone_number')
        }),
        ('Organization & Role', {
            'fields': ('role', 'organization')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Multi-Factor Authentication', {
            'fields': ('mfa_enabled', 'mfa_secret'),
            'classes': ('collapse',)
        }),
        ('Important Dates', {
            'fields': ('date_joined', 'last_login', 'created_at', 'updated_at')
        }),
    )

    add_fieldsets = (
        ('Authentication', {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'phone_number')
        }),
        ('Organization & Role', {
            'fields': ('role', 'organization')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser')
        }),
    )

    def mfa_status(self, obj):
        if obj.mfa_enabled and obj.mfa_secret:
            return format_html('<span style="color: green;">✓ Enabled</span>')
        return format_html('<span style="color: red;">✗ Disabled</span>')
    mfa_status.short_description = 'MFA'


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user_email', 'action', 'resource_type', 'resource_id', 'ip_address']
    list_filter = ['action', 'resource_type', 'timestamp']
    search_fields = ['user__email', 'resource_type', 'resource_id', 'ip_address']
    readonly_fields = ['id', 'user', 'action', 'resource_type', 'resource_id', 'timestamp', 'ip_address', 'changes', 'metadata']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']

    fieldsets = (
        ('Audit Information', {
            'fields': ('id', 'user', 'action', 'resource_type', 'resource_id', 'timestamp')
        }),
        ('Network Information', {
            'fields': ('ip_address',)
        }),
        ('Details', {
            'fields': ('changes', 'metadata')
        }),
    )

    def user_email(self, obj):
        return obj.user.email if obj.user else 'Anonymous'
    user_email.short_description = 'User'

    def has_add_permission(self, request):
        # Audit logs should only be created by the system
        return False

    def has_delete_permission(self, request, obj=None):
        # HIPAA requires audit logs to be preserved
        return False


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_key_short', 'ip_address', 'created_at', 'expires_at', 'status_indicator']
    list_filter = ['is_active', 'created_at', 'expires_at']
    search_fields = ['user__email', 'session_key', 'ip_address']
    readonly_fields = ['id', 'user', 'session_key', 'ip_address', 'user_agent', 'created_at', 'expires_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']

    fieldsets = (
        ('Session Information', {
            'fields': ('id', 'user', 'session_key', 'is_active')
        }),
        ('Network Information', {
            'fields': ('ip_address', 'user_agent')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'expires_at')
        }),
    )

    def session_key_short(self, obj):
        return f"{obj.session_key[:8]}..." if obj.session_key else ''
    session_key_short.short_description = 'Session Key'

    def status_indicator(self, obj):
        if obj.is_expired:
            return format_html('<span style="color: red;">Expired</span>')
        elif obj.is_active:
            return format_html('<span style="color: green;">Active</span>')
        return format_html('<span style="color: gray;">Inactive</span>')
    status_indicator.short_description = 'Status'

    def has_add_permission(self, request):
        # Sessions should only be created by the authentication system
        return False
