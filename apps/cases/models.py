"""
Cases app models for FDSS
Handles patient management, contact tracing, and lab results with encrypted PHI
"""

import uuid
from django.db import models
from django.contrib.gis.db import models as gis_models
from django.core.validators import RegexValidator
from apps.accounts.models import User
from apps.core.encryption import encrypt_value, decrypt_value


class Patient(models.Model):
    """
    Patient records with encrypted PHI (Protected Health Information)
    All sensitive fields are encrypted for HIPAA compliance
    """
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('unknown', 'Unknown'),
    ]

    ETHNICITY_CHOICES = [
        ('hispanic', 'Hispanic or Latino'),
        ('non_hispanic', 'Not Hispanic or Latino'),
        ('unknown', 'Unknown'),
    ]

    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient_id = models.CharField(max_length=50, unique=True, editable=False)

    # Encrypted Personal Information
    _encrypted_first_name = models.TextField()
    _encrypted_last_name = models.TextField()
    _encrypted_date_of_birth = models.TextField()
    _encrypted_phone_number = models.TextField(blank=True)
    _encrypted_email = models.TextField(blank=True)
    _encrypted_address = models.TextField(blank=True)

    # Non-encrypted demographic data (aggregatable for analytics)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    race = models.JSONField(default=list, blank=True, help_text="List of races")
    ethnicity = models.CharField(max_length=20, choices=ETHNICITY_CHOICES)

    # Location (non-encrypted for geographic analysis)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=50, blank=True)
    county = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=10, blank=True)
    location = gis_models.PointField(null=True, blank=True)

    # Non-encrypted metadata
    occupation = models.CharField(max_length=255, blank=True)
    workplace = models.CharField(max_length=255, blank=True)

    # Encrypted medical and contact information
    _encrypted_emergency_contact = models.TextField(blank=True)
    _encrypted_medical_history = models.TextField(blank=True)

    # Vaccination records (encrypted)
    _encrypted_vaccination_records = models.TextField(blank=True)

    # Insurance info (encrypted)
    _encrypted_insurance_info = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
        indexes = [
            models.Index(fields=['patient_id']),
            models.Index(fields=['zip_code']),
            models.Index(fields=['county']),
        ]

    def __str__(self):
        return f"Patient {self.patient_id}"

    def save(self, *args, **kwargs):
        """Auto-generate patient ID if not set"""
        if not self.patient_id:
            from django.utils import timezone
            year = timezone.now().year

            # Get the last patient ID for this year
            last_patient = Patient.objects.filter(
                patient_id__startswith=f"PT-{year}"
            ).order_by('-patient_id').first()

            if last_patient:
                try:
                    last_num = int(last_patient.patient_id.split('-')[-1])
                    new_num = last_num + 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1

            self.patient_id = f"PT-{year}-{new_num:06d}"

        super().save(*args, **kwargs)

    # Properties for transparent encryption/decryption
    @property
    def first_name(self):
        return decrypt_value(self._encrypted_first_name) if self._encrypted_first_name else ''

    @first_name.setter
    def first_name(self, value):
        self._encrypted_first_name = encrypt_value(value) if value else ''

    @property
    def last_name(self):
        return decrypt_value(self._encrypted_last_name) if self._encrypted_last_name else ''

    @last_name.setter
    def last_name(self, value):
        self._encrypted_last_name = encrypt_value(value) if value else ''

    @property
    def date_of_birth(self):
        dob_str = decrypt_value(self._encrypted_date_of_birth) if self._encrypted_date_of_birth else ''
        if dob_str:
            from datetime import datetime
            try:
                return datetime.strptime(dob_str, '%Y-%m-%d').date()
            except ValueError:
                return None
        return None

    @date_of_birth.setter
    def date_of_birth(self, value):
        if value:
            dob_str = value.strftime('%Y-%m-%d') if hasattr(value, 'strftime') else str(value)
            self._encrypted_date_of_birth = encrypt_value(dob_str)
        else:
            self._encrypted_date_of_birth = ''

    @property
    def phone_number(self):
        return decrypt_value(self._encrypted_phone_number) if self._encrypted_phone_number else ''

    @phone_number.setter
    def phone_number(self, value):
        self._encrypted_phone_number = encrypt_value(value) if value else ''

    @property
    def email(self):
        return decrypt_value(self._encrypted_email) if self._encrypted_email else ''

    @email.setter
    def email(self, value):
        self._encrypted_email = encrypt_value(value) if value else ''

    @property
    def address(self):
        return decrypt_value(self._encrypted_address) if self._encrypted_address else ''

    @address.setter
    def address(self, value):
        self._encrypted_address = encrypt_value(value) if value else ''

    def get_full_name(self):
        """Return the patient's full name (decrypted)"""
        return f"{self.first_name} {self.last_name}".strip()


class ContactTrace(models.Model):
    """
    Contact tracing records for disease surveillance
    """
    EXPOSURE_TYPE_CHOICES = [
        ('household', 'Household'),
        ('workplace', 'Workplace'),
        ('social', 'Social'),
        ('healthcare', 'Healthcare'),
        ('travel', 'Travel'),
        ('other', 'Other'),
    ]

    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    MONITORING_STATUS_CHOICES = [
        ('identified', 'Identified'),
        ('contacted', 'Contacted'),
        ('monitoring', 'Monitoring'),
        ('cleared', 'Cleared'),
        ('became_case', 'Became Case'),
        ('lost', 'Lost to Follow-up'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(
        'surveillance.Case',
        on_delete=models.CASCADE,
        related_name='contacts'
    )
    contact_person = models.ForeignKey(
        Patient,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='contact_traces',
        help_text="Link to patient if they exist in system"
    )

    # Encrypted contact information (if not linked to patient)
    _encrypted_contact_name = models.TextField(blank=True)
    _encrypted_contact_phone = models.TextField(blank=True)
    _encrypted_contact_email = models.TextField(blank=True)
    _encrypted_contact_address = models.TextField(blank=True)

    # Exposure details
    relationship = models.CharField(max_length=255, blank=True)
    exposure_date = models.DateField()
    exposure_type = models.CharField(max_length=20, choices=EXPOSURE_TYPE_CHOICES)
    exposure_duration = models.IntegerField(null=True, blank=True, help_text="Duration in minutes")
    exposure_setting = models.TextField(blank=True)

    # Monitoring
    contact_priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    monitoring_status = models.CharField(
        max_length=20,
        choices=MONITORING_STATUS_CHOICES,
        default='identified'
    )
    last_contact_date = models.DateField(null=True, blank=True)
    symptoms_onset_date = models.DateField(null=True, blank=True)

    # Quarantine
    quarantine_start_date = models.DateField(null=True, blank=True)
    quarantine_end_date = models.DateField(null=True, blank=True)

    # Assignment
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_contacts'
    )

    notes = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-exposure_date']
        verbose_name = 'Contact Trace'
        verbose_name_plural = 'Contact Traces'
        indexes = [
            models.Index(fields=['case', 'monitoring_status']),
            models.Index(fields=['contact_priority']),
            models.Index(fields=['-exposure_date']),
        ]

    def __str__(self):
        contact_name = self.contact_person.get_full_name() if self.contact_person else self.contact_name
        return f"Contact of {self.case.case_number}: {contact_name}"

    @property
    def contact_name(self):
        return decrypt_value(self._encrypted_contact_name) if self._encrypted_contact_name else ''

    @contact_name.setter
    def contact_name(self, value):
        self._encrypted_contact_name = encrypt_value(value) if value else ''


class CaseFollowUp(models.Model):
    """
    Follow-up visits and status updates for cases
    """
    FOLLOWUP_TYPE_CHOICES = [
        ('phone', 'Phone Call'),
        ('in_person', 'In-Person Visit'),
        ('virtual', 'Virtual/Video'),
        ('email', 'Email'),
    ]

    PATIENT_STATUS_CHOICES = [
        ('improving', 'Improving'),
        ('stable', 'Stable'),
        ('worsening', 'Worsening'),
        ('recovered', 'Recovered'),
        ('hospitalized', 'Hospitalized'),
        ('deceased', 'Deceased'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(
        'surveillance.Case',
        on_delete=models.CASCADE,
        related_name='followups'
    )
    followup_date = models.DateTimeField()
    followup_type = models.CharField(max_length=20, choices=FOLLOWUP_TYPE_CHOICES)
    conducted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='conducted_followups'
    )

    patient_status = models.CharField(max_length=20, choices=PATIENT_STATUS_CHOICES)
    symptoms_update = models.JSONField(
        default=dict,
        blank=True,
        help_text="Current symptoms and their severity"
    )
    compliance = models.BooleanField(
        default=True,
        help_text="Is patient complying with quarantine/isolation?"
    )
    additional_contacts = models.JSONField(
        default=list,
        blank=True,
        help_text="New contacts identified during follow-up"
    )
    notes = models.TextField(blank=True)
    next_followup_date = models.DateField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-followup_date']
        verbose_name = 'Case Follow-up'
        verbose_name_plural = 'Case Follow-ups'
        indexes = [
            models.Index(fields=['case', '-followup_date']),
            models.Index(fields=['conducted_by']),
        ]

    def __str__(self):
        return f"Follow-up for {self.case.case_number} on {self.followup_date.date()}"


class LabResult(models.Model):
    """
    Laboratory test results for cases
    """
    RESULT_CHOICES = [
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('indeterminate', 'Indeterminate'),
        ('pending', 'Pending'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(
        'surveillance.Case',
        on_delete=models.CASCADE,
        related_name='lab_results'
    )

    # Lab Information
    lab_name = models.CharField(max_length=255)
    lab_order_number = models.CharField(max_length=100, blank=True)

    # Test Details
    test_type = models.CharField(max_length=100, help_text="Type of test (PCR, Antigen, etc.)")
    test_name = models.CharField(max_length=255)
    specimen_type = models.CharField(max_length=100, help_text="Blood, Nasal Swab, etc.")

    # Dates
    collection_date = models.DateField()
    received_date = models.DateField(null=True, blank=True)
    test_date = models.DateField(null=True, blank=True)
    result_date = models.DateField(null=True, blank=True)

    # Results
    result = models.CharField(max_length=20, choices=RESULT_CHOICES)
    quantitative_result = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Numeric result value"
    )
    units = models.CharField(max_length=50, blank=True)
    reference_range = models.CharField(max_length=100, blank=True)
    interpretation = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-result_date', '-collection_date']
        verbose_name = 'Lab Result'
        verbose_name_plural = 'Lab Results'
        indexes = [
            models.Index(fields=['case', '-result_date']),
            models.Index(fields=['result']),
            models.Index(fields=['lab_order_number']),
        ]

    def __str__(self):
        return f"{self.test_name} for {self.case.case_number}: {self.get_result_display()}"
