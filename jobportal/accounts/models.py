from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    ROLE_CHOICES = [('seeker', 'Job Seeker'),('recruiter', 'Recruiter'),]
    
    role = models.CharField(max_length=10,choices=ROLE_CHOICES,default='seeker',verbose_name="User Role")
    phone = models.CharField(max_length=15, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    class Meta:
        verbose_name = "Custom User"
        verbose_name_plural = "Custom Users"