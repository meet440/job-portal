# jobs/admin.py
from django.contrib import admin
from .models import Job, JobApplication, SavedJob

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'location', 'job_type', 'posted_by', 'posted_date', 'is_active')
    list_filter = ('job_type', 'is_active', 'posted_date', 'location')
    search_fields = ('title', 'company', 'description', 'skills_required')
    ordering = ('-posted_date',)
    
    # Show readonly fields for better view
    readonly_fields = ('posted_date',)


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'applicant', 'status', 'applied_date')
    list_filter = ('status', 'applied_date')
    search_fields = ('job__title', 'applicant__username', 'extracted_skills')
    ordering = ('-applied_date',)


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'saved_date')
    list_filter = ('saved_date',)
    search_fields = ('user__username', 'job__title')