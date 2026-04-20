# dashboard/views.py
from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from jobs.models import Job, JobApplication, SavedJob
from django.db.models import Count

@login_required
def recruiter_dashboard(request):
    if request.user.role != 'recruiter':
        return redirect('jobs:job_list')
    
    # Stats for recruiter
    total_jobs = Job.objects.filter(posted_by=request.user).count()
    total_applications = JobApplication.objects.filter(job__posted_by=request.user).count()
    
    # Applications per job (for chart)
    jobs_with_apps = Job.objects.filter(posted_by=request.user).annotate(
        app_count=Count('applications')
    ).order_by('-app_count')[:5]
    
    job_titles = [job.title for job in jobs_with_apps]
    app_counts = [job.app_count for job in jobs_with_apps]
    
    context = {
        'total_jobs': total_jobs,
        'total_applications': total_applications,
        'job_titles': job_titles,
        'app_counts': app_counts,
        'recent_applications': JobApplication.objects.filter(
            job__posted_by=request.user
        ).select_related('job', 'applicant').order_by('-applied_date')[:10]
    }
    return render(request, 'dashboard/recruiter_dashboard.html', context)


@login_required
def seeker_dashboard(request):
    if request.user.role != 'seeker':
        return redirect('jobs:job_list')
    
    applied_count = JobApplication.objects.filter(applicant=request.user).count()
    saved_count = SavedJob.objects.filter(user=request.user).count()
    
    # Simple status distribution for pie chart
    status_data = JobApplication.objects.filter(applicant=request.user).values('status').annotate(count=Count('status'))
    status_labels = [item['status'].capitalize() for item in status_data]
    status_counts = [item['count'] for item in status_data]
    
    context = {
        'applied_count': applied_count,
        'saved_count': saved_count,
        'status_labels': status_labels,
        'status_counts': status_counts,
        'recent_applications': JobApplication.objects.filter(
            applicant=request.user
        ).select_related('job').order_by('-applied_date')[:5]
    }
    return render(request, 'dashboard/seeker_dashboard.html', context)