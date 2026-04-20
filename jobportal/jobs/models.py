from django.db import models
from django.conf import settings
from django.utils import timezone

class Job(models.Model):
    posted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posted_jobs',limit_choices_to={'role': 'recruiter'})
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=150)
    description = models.TextField()
    JOB_TYPE_CHOICES = [('full_time', 'Full Time'),('part_time', 'Part Time'),('internship', 'Internship'),('contract', 'Contract'),]
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full_time')
    EXPERIENCE_CHOICES = [('0-1', '0-1 year'),('1-3', '1-3 years'),('3-5', '3-5 years'),('5+', '5+ years'),]
    experience = models.CharField(max_length=10, choices=EXPERIENCE_CHOICES, default='0-1')
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    skills_required = models.TextField(blank=True, help_text="Comma separated skills e.g. Python, Django, SQL")
    posted_date = models.DateTimeField(auto_now_add=True)
    deadline = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.title} at {self.company}"
    
    class Meta:
        ordering = ['-posted_date']
        verbose_name = "Job"
        verbose_name_plural = "Jobs"
    
    @property
    def salary_range(self):
        if self.salary_min and self.salary_max:
            return f"₹{self.salary_min:,} - ₹{self.salary_max:,}"
        elif self.salary_min:
            return f"₹{self.salary_min:,}+"
        return "Not disclosed"


class JobApplication(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/', help_text="Upload PDF or DOC/DOCX resume")
    cover_letter = models.TextField(blank=True, null=True)
    applied_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('shortlisted', 'Shortlisted'),
            ('rejected', 'Rejected'),
            ('accepted', 'Accepted'),
        ],
        default='pending'
    )
    extracted_skills = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.applicant.username} applied for {self.job.title}"
    
    class Meta:
        unique_together = ('job', 'applicant')  
        ordering = ['-applied_date']


class SavedJob(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_jobs')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='saved_by')
    saved_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} saved {self.job.title}"
    
    class Meta:
        unique_together = ('user', 'job')  # Prevent duplicate saves
        ordering = ['-saved_date']