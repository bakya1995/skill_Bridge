from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Login(models.Model):
    ROLE_CHOICES = (
        ('Employee', 'Employee'),
        ('Employer', 'Employer'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField(max_length=100)
    mobile_no = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Employee')
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'login'
    
    def __str__(self):
        return self.name

class Employee(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    location = models.CharField(max_length=100, blank=True)
    qualification = models.CharField(max_length=100, blank=True)
    skills = models.TextField()
    experience = models.IntegerField(default=0)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.full_name


class Employer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employer')
    company_name = models.CharField(max_length=150)
    industry_type = models.CharField(max_length=100)
    office_address = models.TextField()
    contact_name = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=20)
    office_email = models.EmailField()
    gst_number = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.company_name


class Job(models.Model):
    JOB_TYPES = (
        ('Full-time', 'Full-time'),
        ('Part-time', 'Part-time'),
        ('Contract', 'Contract'),
        ('Internship', 'Internship'),
    )

    employer = models.ForeignKey(Employer, on_delete=models.CASCADE, related_name='jobs')
    title = models.CharField(max_length=150)
    vacancy = models.PositiveIntegerField(default=1)
    experience = models.CharField(max_length=100)
    location = models.CharField(max_length=100, blank=True)
    skills = models.TextField()
    salary_range = models.CharField(max_length=100)
    job_type = models.CharField(max_length=50, choices=JOB_TYPES, default='Full-time')
    description = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class JobApplication(models.Model):
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    )

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE, related_name='job_applications')
    applicant = models.ForeignKey(Employee, null=True, blank=True, on_delete=models.CASCADE, related_name='job_applications')
    applicant_name = models.CharField(max_length=100)
    applicant_email = models.EmailField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.applicant_name} - {self.job.title}'


class SavedJob(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_jobs')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='saved_by')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('user', 'job')

    def __str__(self):
        return f'{self.user.username} - {self.job.title}'


class Resume(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='resume')
    full_name = models.CharField(max_length=100)
    father_name = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    contact = models.CharField(max_length=20)
    email = models.EmailField()
    qualification = models.CharField(max_length=150, blank=True)
    languages = models.CharField(max_length=200, blank=True)
    academic_detail = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    career_objective = models.TextField(blank=True)
    place = models.CharField(max_length=100, blank=True)
    declaration_date = models.DateField(null=True, blank=True)
    signature = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Resume - {self.full_name}'
