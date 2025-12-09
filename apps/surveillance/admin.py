"""
Django admin configuration for surveillance app
"""

from django.contrib import admin
from django.contrib.gis.admin import OSMGeoAdmin
from django.utils.html import format_html
from .models import Disease, Case, Outbreak, OutbreakCase, SurveillanceData


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ['name', 'icd_code', 'category', 'severity', 'reportable_badge', 'reporting_timeframe', 'is_active']
    list_filter = ['category', 'severity', 'reportable', 'is_active', 'created_at']
    search_fields = ['name', 'icd_code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'icd_code', 'category', 'severity', 'description')
        }),
        ('Reporting', {
            'fields': ('reportable', 'reporting_timeframe')
        }),
        ('Characteristics', {
            'fields': ('symptoms', 'transmission_methods', 'incubation_period_min', 'incubation_period_max')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def reportable_badge(self, obj):
        if obj.reportable:
            return format_html('<span style="color: red; font-weight: bold;">YES</span>')
        return 'No'
    reportable_badge.short_description = 'Reportable'


class OutbreakCaseInline(admin.TabularInline):
    model = OutbreakCase
    extra = 0
    readonly_fields = ['added_date']
    fields = ['case', 'association_type', 'notes', 'added_date']


@admin.register(Case)
class CaseAdmin(OSMGeoAdmin):
    list_display = ['case_number', 'disease', 'patient', 'status', 'onset_date', 'report_date', 'organization', 'assigned_to']
    list_filter = ['status', 'case_classification', 'outcome', 'hospitalized', 'disease', 'organization', 'report_date']
    search_fields = ['case_number', 'patient__patient_id', 'city', 'county', 'zip_code']
    readonly_fields = ['id', 'case_number', 'report_date', 'created_at', 'updated_at']
    date_hierarchy = 'report_date'
    ordering = ['-report_date']

    fieldsets = (
        ('Case Information', {
            'fields': ('id', 'case_number', 'disease', 'patient', 'status', 'case_classification')
        }),
        ('Assignment', {
            'fields': ('reporter', 'assigned_to', 'organization')
        }),
        ('Dates', {
            'fields': ('onset_date', 'diagnosis_date', 'report_date')
        }),
        ('Location', {
            'fields': ('location', 'address', 'city', 'state', 'county', 'zip_code')
        }),
        ('Medical Information', {
            'fields': ('exposure_history', 'risk_factors', 'hospitalized', 'hospitalization_date', 'icu_admission')
        }),
        ('Outcome', {
            'fields': ('outcome', 'outcome_date')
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

    def save_model(self, request, obj, form, change):
        if not change:  # New case
            obj.reporter = request.user
        super().save_model(request, obj, form, change)


@admin.register(Outbreak)
class OutbreakAdmin(OSMGeoAdmin):
    list_display = ['outbreak_number', 'name', 'disease', 'status', 'start_date', 'total_cases', 'deaths', 'cfr_display']
    list_filter = ['status', 'disease', 'start_date']
    search_fields = ['outbreak_number', 'name']
    readonly_fields = ['id', 'outbreak_number', 'created_at', 'updated_at']
    date_hierarchy = 'start_date'
    ordering = ['-start_date']
    inlines = [OutbreakCaseInline]

    fieldsets = (
        ('Outbreak Information', {
            'fields': ('id', 'outbreak_number', 'name', 'disease', 'status')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Geographic Data', {
            'fields': ('epicenter_location', 'geographic_extent')
        }),
        ('Case Counts', {
            'fields': ('total_cases', 'confirmed_cases', 'suspected_cases', 'deaths')
        }),
        ('Epidemiological Metrics', {
            'fields': ('attack_rate', 'case_fatality_rate', 'reproduction_number')
        }),
        ('Management', {
            'fields': ('lead_investigator', 'organization', 'response_measures')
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

    def cfr_display(self, obj):
        if obj.case_fatality_rate:
            color = 'red' if obj.case_fatality_rate > 10 else 'orange' if obj.case_fatality_rate > 5 else 'green'
            return format_html('<span style="color: {};">{:.2f}%</span>', color, obj.case_fatality_rate)
        return '-'
    cfr_display.short_description = 'CFR'


@admin.register(OutbreakCase)
class OutbreakCaseAdmin(admin.ModelAdmin):
    list_display = ['outbreak', 'case', 'association_type', 'added_date']
    list_filter = ['association_type', 'outbreak', 'added_date']
    search_fields = ['outbreak__name', 'case__case_number']
    readonly_fields = ['added_date']
    fieldsets = (
        ('Association', {
            'fields': ('outbreak', 'case', 'association_type')
        }),
        ('Details', {
            'fields': ('added_date', 'notes')
        }),
    )


@admin.register(SurveillanceData)
class SurveillanceDataAdmin(admin.ModelAdmin):
    list_display = ['disease', 'organization', 'date', 'new_cases', 'total_cases', 'active_cases', 'deaths', 'positive_rate_display']
    list_filter = ['disease', 'organization', 'date']
    search_fields = ['disease__name', 'organization__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'date'
    ordering = ['-date']

    fieldsets = (
        ('Identification', {
            'fields': ('id', 'disease', 'organization', 'date')
        }),
        ('Case Counts', {
            'fields': ('total_cases', 'new_cases', 'active_cases', 'recovered_cases', 'deaths')
        }),
        ('Testing Data', {
            'fields': ('tests_conducted', 'positive_rate')
        }),
        ('Breakdowns', {
            'fields': ('geographic_data', 'demographic_data'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def positive_rate_display(self, obj):
        if obj.positive_rate:
            color = 'red' if obj.positive_rate > 10 else 'orange' if obj.positive_rate > 5 else 'green'
            return format_html('<span style="color: {};">{:.2f}%</span>', color, obj.positive_rate)
        return '-'
    positive_rate_display.short_description = 'Positive Rate'
