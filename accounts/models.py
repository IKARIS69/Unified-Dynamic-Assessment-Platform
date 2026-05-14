from django.contrib.auth.models import (
    AbstractBaseUser,
    PermissionsMixin,
    BaseUserManager
)

from django.db import models
from django.utils import timezone
from django.conf import settings


# =====================================================
# USER MANAGER
# =====================================================

class UserManager(BaseUserManager):

    def create_user(self, email, password=None, role='candidate'):

        if not email:
            raise ValueError('Email is required')

        user = self.model(
            email=self.normalize_email(email),
            role=role
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None):

        user = self.create_user(
            email=email,
            password=password,
            role='admin'
        )

        user.is_staff = True
        user.is_superuser = True

        user.save(using=self._db)

        return user


# =====================================================
# USER MODEL
# =====================================================

class User(AbstractBaseUser, PermissionsMixin):

    ROLE_CHOICES = (
        ('candidate', 'Candidate'),
        ('recruiter', 'Recruiter'),
        ('admin', 'Admin'),
    )

    email = models.EmailField(unique=True)

    name = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    is_active = models.BooleanField(default=True)

    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        default=timezone.now
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'

    def __str__(self):
        return self.email


# =====================================================
# JOB MODEL
# =====================================================

class Job(models.Model):

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('closed', 'Closed'),
    )

    EMPLOYMENT_CHOICES = (
        ('internship', 'Internship'),
        ('full_time', 'Full Time'),
        ('contract', 'Contract'),
    )

    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='jobs'
    )

    company_name = models.CharField(max_length=255)

    title = models.CharField(max_length=255)

    description = models.TextField()

    location = models.CharField(max_length=255)

    skills_required = models.TextField()

    min_experience = models.PositiveIntegerField()

    max_experience = models.PositiveIntegerField()

    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_CHOICES
    )

    salary_min = models.IntegerField(
        null=True,
        blank=True
    )

    salary_max = models.IntegerField(
        null=True,
        blank=True
    )

    coding_required = models.BooleanField(default=False)

    cutoff_score = models.IntegerField(
        null=True,
        blank=True
    )

    application_deadline = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active'
    )

    created_at = models.DateTimeField(
        default=timezone.now
    )

    def __str__(self):
        return self.title


# =====================================================
# APPLICATION MODEL
# =====================================================

class Application(models.Model):

    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('selected', 'Selected'),
    )

    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    job = models.ForeignKey(
        'Job',
        on_delete=models.CASCADE,
        related_name='applications'
    )

    # ==========================================
    # PROFILE INFORMATION
    # ==========================================

    full_name = models.CharField(
        max_length=200,
        null=True,
        blank=True
    )

    phone = models.CharField(
        max_length=15,
        null=True,
        blank=True
    )

    education = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    experience = models.IntegerField(
        null=True,
        blank=True
    )

    skills = models.TextField(
        null=True,
        blank=True
    )

    # ==========================================
    # RESUME + EVALUATION
    # ==========================================

    resume = models.FileField(
        upload_to='resumes/',
        null=True,
        blank=True
    )

    # Resume Score
    score = models.IntegerField(
        null=True,
        blank=True
    )

    # ==========================================
    # UNIFIED SCORING SYSTEM
    # ==========================================

    assessment_score = models.FloatField(default=0)

    interview_score = models.FloatField(default=0)

    final_score = models.FloatField(default=0)

    # ==========================================
    # STATUS
    # ==========================================

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='applied'
    )

    applied_at = models.DateTimeField(
        default=timezone.now
    )

    test_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('candidate', 'job')

    def __str__(self):
        return f'{self.candidate.email} - {self.job.title}'


# =====================================================
# RECRUITER PROFILE
# =====================================================

class RecruiterProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recruiter_profile'
    )

    # ==========================================
    # PERSONAL DETAILS
    # ==========================================

    full_name = models.CharField(max_length=255)

    designation = models.CharField(max_length=255)

    phone = models.CharField(max_length=15)

    linkedin_url = models.URLField(blank=True)

    # ==========================================
    # COMPANY DETAILS
    # ==========================================

    company_name = models.CharField(max_length=255)

    company_website = models.URLField(blank=True)

    company_location = models.CharField(max_length=255)

    industry_type = models.CharField(max_length=255)

    company_size = models.CharField(max_length=100)

    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.company_name} - {self.user.email}"