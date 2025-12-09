"""
Django admin configuration for cases app
"""

from django.contrib import admin
from django.contrib.gis.admin import OSMGeoAdmin
from django.utils.html import format_html
from .models import Patient, ContactTrace, CaseFollowUp, LabResult


@admin.register(Patient)
class PatientAdmin(OSMGeoAdmin):
    list_display = ['patient_id', 'gender', 'ethnicity', 'city', 'county', 'state', 'created_at']
    list_filter = ['gender', 'ethnicity', 'state', 'county', 'created_at']
    search_fields = ['patient_id', 'city', 'county', 'zip_code']
    readonly_fields = ['id', 'patient_id', 'created_at', 'updated_at']
    ordering = ['-created_at']

    fieldsets = (
        ('Patient ID', {
            'fields': ('id', 'patient_id')
        }),
        ('Personal Information (Encrypted)', {
            'fields': ('_encrypted_first_name', '_encrypted_last_name', '_encrypted_date_of_birth'),
            'description': 'These fields are encrypted for HIPAA compliance'
        }),
        ('Demographics', {
            'fields': ('gender', 'race', 'ethnicity')
        }),
        ('Contact Information (Encrypted)', {
            'fields': ('_encrypted_phone_number', '_encrypted_email'),
            'classes': ('collapse',)
        }),
        ('Location', {
            'fields': ('location', '_encrypted_address', 'city', 'state', 'county', 'zip_code')
        }),
        ('Occupation', {
            'fields': ('occupation', 'workplace'),
            'classes': ('collapse',)
        }),
        ('Medical & Emergency Contact (Encrypted)', {
            'fields': ('_encrypted_emergency_contact', '_encrypted_medical_history', '_encrypted_vaccination_records', '_encrypted_insurance_info'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        # Make encrypted fields read-only after creation
        # In production, you'd want a special interface for viewing decrypted data
        if obj:  # Editing
            return self.readonly_fields + ('_encrypted_first_name', '_encrypted_last_name', '_encrypted_date_of_birth')
        return self.readonly_fields


class LabResultInline(admin.TabularInline):
    model = LabResult
    extra = 0
    fields = ['test_name', 'collection_date', 'result', 'result_date']
    readonly_fields = ['result_date']


@admin.register(ContactTrace)
class ContactTraceAdmin(admin.ModelAdmin):
    list_display = ['case', 'exposure_date', 'exposure_type', 'contact_priority', 'monitoring_status', 'assigned_to']
    list_filter = ['exposure_type', 'contact_priority', 'monitoring_status', 'exposure_date']
    search_fields = ['case__case_number', '_encrypted_contact_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'exposure_date'
    ordering = ['-exposure_date']

    fieldsets = (
        ('Case Information', {
            'fields': ('id', 'case', 'contact_person')
        }),
        ('Contact Information (Encrypted)', {
            'fields': ('_encrypted_contact_name', '_encrypted_contact_phone', '_encrypted_contact_email', '_encrypted_contact_address'),
            'description': 'Leave blank if contact_person is linked'
        }),
        ('Exposure Details', {
            'fields': ('relationship', 'exposure_date', 'exposure_type', 'exposure_duration', 'exposure_setting')
        }),
        ('Monitoring', {
            'fields': ('contact_priority', 'monitoring_status', 'last_contact_date', 'symptoms_onset_date')
        }),
        ('Quarantine', {
            'fields': ('quarantine_start_date', 'quarantine_end_date'),
            'classes': ('collapse',)
        }),
        ('Assignment', {
            'fields': ('assigned_to',)
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CaseFollowUp)
class CaseFollowUpAdmin(admin.ModelAdmin):
    list_display = ['case', 'followup_date', 'followup_type', 'patient_status', 'conducted_by', 'compliance_badge']
    list_filter = ['followup_type', 'patient_status', 'compliance', 'followup_date']
    search_fields = ['case__case_number']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'followup_date'
    ordering = ['-followup_date']

    fieldsets = (
        ('Follow-up Information', {
            'fields': ('id', 'case', 'followup_date', 'followup_type', 'conducted_by')
        }),
        ('Patient Status', {
            'fields': ('patient_status', 'symptoms_update', 'compliance')
        }),
        ('Additional Information', {
            'fields': ('additional_contacts', 'next_followup_date')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def compliance_badge(self, obj):
        if obj.compliance:
            return format_html('<span style="color: green;">✓ Yes</span>')
        return format_html('<span style="color: red;">✗ No</span>')
    compliance_badge.short_description = 'Compliant'


@admin.register(LabResult)
class LabResultAdmin(admin.ModelAdmin):
    list_display = ['case', 'test_name', 'collection_date', 'result_badge', 'result_date', 'lab_name']
    list_filter = ['result', 'test_type', 'collection_date', 'result_date']
    search_fields = ['case__case_number', 'lab_order_number', 'test_name', 'lab_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'collection_date'
    ordering = ['-result_date', '-collection_date']

    fieldsets = (
        ('Lab Information', {
            'fields': ('id', 'case', 'lab_name', 'lab_order_number')
        }),
        ('Test Details', {
            'fields': ('test_type', 'test_name', 'specimen_type')
        }),
        ('Dates', {
            'fields': ('collection_date', 'received_date', 'test_date', 'result_date')
        }),
        ('Results', {
            'fields': ('result', 'quantitative_result', 'units', 'reference_range', 'interpretation')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def result_badge(self, obj):
        colors = {
            'positive': 'red',
            'negative': 'green',
            'indeterminate': 'orange',
            'pending': 'gray'
        }
        color = colors.get(obj.result, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_result_display()
        )
    result_badge.short_description = 'Result'
