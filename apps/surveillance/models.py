"""
Surveillance app models for FDSS
Handles disease definitions, case tracking, and outbreak management
"""

import uuid
from django.db import models
from django.contrib.gis.db import models as gis_models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.accounts.models import User, Organization


class Disease(models.Model):
    """
    Disease definitions with ICD codes and characteristics
    """
    CATEGORY_CHOICES = [
        ('viral', 'Viral'),
        ('bacterial', 'Bacterial'),
        ('parasitic', 'Parasitic'),
        ('fungal', 'Fungal'),
        ('prion', 'Prion'),
        ('other', 'Other'),
    ]

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, unique=True)
    icd_code = models.CharField(max_length=20, blank=True, help_text="ICD-10 or ICD-11 code")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    reportable = models.BooleanField(default=True, help_text="Is this a reportable disease?")
    reporting_timeframe = models.IntegerField(
        default=24,
        help_text="Hours within which the disease must be reported"
    )
    symptoms = models.JSONField(
        default=list,
        blank=True,
        help_text="List of common symptoms"
    )
    transmission_methods = models.JSONField(
        default=list,
        blank=True,
        help_text="Methods of transmission (airborne, contact, etc.)"
    )
    incubation_period_min = models.IntegerField(
        null=True,
        blank=True,
        help_text="Minimum incubation period in days"
    )
    incubation_period_max = models.IntegerField(
        null=True,
        blank=True,
        help_text="Maximum incubation period in days"
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Disease'
        verbose_name_plural = 'Diseases'
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['icd_code']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return f"{self.name} ({self.icd_code})" if self.icd_code else self.name


class Case(models.Model):
    """
    Individual disease case records with geospatial data
    """
    STATUS_CHOICES = [
        ('suspected', 'Suspected'),
        ('probable', 'Probable'),
        ('confirmed', 'Confirmed'),
        ('ruled_out', 'Ruled Out'),
    ]

    CLASSIFICATION_CHOICES = [
        ('indigenous', 'Indigenous'),
        ('imported', 'Imported'),
        ('unknown', 'Unknown'),
    ]

    OUTCOME_CHOICES = [
        ('recovered', 'Recovered'),
        ('deceased', 'Deceased'),
        ('ongoing', 'Ongoing'),
        ('unknown', 'Unknown'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case_number = models.CharField(max_length=50, unique=True, editable=False)

    # Foreign Keys
    patient = models.ForeignKey(
        'cases.Patient',
        on_delete=models.PROTECT,
        related_name='cases'
    )
    disease = models.ForeignKey(
        Disease,
        on_delete=models.PROTECT,
        related_name='cases'
    )
    reporter = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='reported_cases'
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_cases'
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name='cases'
    )

    # Case Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='suspected')
    case_classification = models.CharField(
        max_length=20,
        choices=CLASSIFICATION_CHOICES,
        default='unknown'
    )

    # Dates
    onset_date = models.DateField(help_text="Date of symptom onset")
    diagnosis_date = models.DateField(null=True, blank=True)
    report_date = models.DateField(auto_now_add=True)

    # Location (PostGIS)
    location = gis_models.PointField(null=True, blank=True, help_text="Geographic coordinates")
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=50, blank=True)
    county = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=10, blank=True)

    # Medical Information
    exposure_history = models.JSONField(
        default=dict,
        blank=True,
        help_text="Details of potential exposure"
    )
    risk_factors = models.JSONField(
        default=list,
        blank=True,
        help_text="Risk factors for this case"
    )
    hospitalized = models.BooleanField(default=False)
    hospitalization_date = models.DateField(null=True, blank=True)
    icu_admission = models.BooleanField(default=False)

    # Outcome
    outcome = models.CharField(
        max_length=20,
        choices=OUTCOME_CHOICES,
        default='ongoing'
    )
    outcome_date = models.DateField(null=True, blank=True)

    # Notes
    notes = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-report_date', '-onset_date']
        verbose_name = 'Case'
        verbose_name_plural = 'Cases'
        indexes = [
            models.Index(fields=['case_number']),
            models.Index(fields=['disease', '-report_date']),
            models.Index(fields=['status']),
            models.Index(fields=['organization']),
            models.Index(fields=['-onset_date']),
        ]

    def __str__(self):
        return f"Case {self.case_number} - {self.disease.name}"

    def save(self, *args, **kwargs):
        """Auto-generate case number if not set"""
        if not self.case_number:
            # Generate case number: YEAR-DISEASE_INITIALS-XXXXX
            from django.utils import timezone
            year = timezone.now().year
            disease_initials = ''.join([word[0] for word in self.disease.name.split()[:3]]).upper()

            # Get the last case number for this disease this year
            last_case = Case.objects.filter(
                case_number__startswith=f"{year}-{disease_initials}"
            ).order_by('-case_number').first()

            if last_case:
                try:
                    last_num = int(last_case.case_number.split('-')[-1])
                    new_num = last_num + 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1

            self.case_number = f"{year}-{disease_initials}-{new_num:05d}"

        super().save(*args, **kwargs)


class Outbreak(models.Model):
    """
    Disease outbreak tracking with epidemiological metrics
    """
    STATUS_CHOICES = [
        ('monitoring', 'Monitoring'),
        ('active', 'Active'),
        ('contained', 'Contained'),
        ('closed', 'Closed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    outbreak_number = models.CharField(max_length=50, unique=True, editable=False)
    disease = models.ForeignKey(
        Disease,
        on_delete=models.PROTECT,
        related_name='outbreaks'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='monitoring')

    # Dates
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    # Geographic Data
    epicenter_location = gis_models.PointField(null=True, blank=True)
    geographic_extent = gis_models.PolygonField(null=True, blank=True)

    # Epidemiological Metrics
    total_cases = models.IntegerField(default=0)
    confirmed_cases = models.IntegerField(default=0)
    suspected_cases = models.IntegerField(default=0)
    deaths = models.IntegerField(default=0)

    attack_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage of population affected"
    )
    case_fatality_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage of cases that resulted in death"
    )
    reproduction_number = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="R0 - Average number of secondary infections"
    )

    # Management
    lead_investigator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='led_outbreaks'
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name='outbreaks'
    )
    response_measures = models.JSONField(
        default=list,
        blank=True,
        help_text="List of response measures taken"
    )
    notes = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        verbose_name = 'Outbreak'
        verbose_name_plural = 'Outbreaks'
        indexes = [
            models.Index(fields=['outbreak_number']),
            models.Index(fields=['disease', '-start_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.outbreak_number})"

    def save(self, *args, **kwargs):
        """Auto-generate outbreak number if not set"""
        if not self.outbreak_number:
            from django.utils import timezone
            year = timezone.now().year

            # Get the last outbreak number for this year
            last_outbreak = Outbreak.objects.filter(
                outbreak_number__startswith=f"OB-{year}"
            ).order_by('-outbreak_number').first()

            if last_outbreak:
                try:
                    last_num = int(last_outbreak.outbreak_number.split('-')[-1])
                    new_num = last_num + 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1

            self.outbreak_number = f"OB-{year}-{new_num:04d}"

        super().save(*args, **kwargs)


class OutbreakCase(models.Model):
    """
    Link between outbreaks and individual cases
    """
    ASSOCIATION_CHOICES = [
        ('primary', 'Primary Case'),
        ('secondary', 'Secondary Case'),
        ('tertiary', 'Tertiary Case'),
        ('unknown', 'Unknown'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    outbreak = models.ForeignKey(
        Outbreak,
        on_delete=models.CASCADE,
        related_name='outbreak_cases'
    )
    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name='outbreak_associations'
    )
    association_type = models.CharField(
        max_length=20,
        choices=ASSOCIATION_CHOICES,
        default='unknown'
    )
    added_date = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['outbreak', 'case']
        verbose_name = 'Outbreak Case'
        verbose_name_plural = 'Outbreak Cases'
        indexes = [
            models.Index(fields=['outbreak', 'association_type']),
        ]

    def __str__(self):
        return f"{self.outbreak.name} - {self.case.case_number}"


class SurveillanceData(models.Model):
    """
    Aggregated surveillance statistics by date and region
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    disease = models.ForeignKey(
        Disease,
        on_delete=models.CASCADE,
        related_name='surveillance_data'
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='surveillance_data'
    )
    date = models.DateField(db_index=True)

    # Case Counts
    total_cases = models.IntegerField(default=0)
    new_cases = models.IntegerField(default=0)
    active_cases = models.IntegerField(default=0)
    recovered_cases = models.IntegerField(default=0)
    deaths = models.IntegerField(default=0)

    # Testing Data
    tests_conducted = models.IntegerField(default=0)
    positive_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    # Geographic and Demographic Breakdowns
    geographic_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Breakdown by geographic regions"
    )
    demographic_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Breakdown by demographics (age, gender, etc.)"
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['disease', 'organization', 'date']
        ordering = ['-date']
        verbose_name = 'Surveillance Data'
        verbose_name_plural = 'Surveillance Data'
        indexes = [
            models.Index(fields=['disease', '-date']),
            models.Index(fields=['organization', '-date']),
        ]

    def __str__(self):
        return f"{self.disease.name} - {self.organization.name} - {self.date}"
