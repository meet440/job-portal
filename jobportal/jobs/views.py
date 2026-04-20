# jobs/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Job, JobApplication, SavedJob
from .forms import JobForm, JobApplicationForm  # We will create forms next


class JobListView(ListView):
    model = Job
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 9  

    def get_queryset(self):
        queryset = Job.objects.filter(is_active=True)
        
        # Search by title or company
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) | 
                Q(company__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        # Filter by location
        location = self.request.GET.get('location')
        if location:
            queryset = queryset.filter(location__icontains=location)
        
        # Filter by job type
        job_type = self.request.GET.get('job_type')
        if job_type:
            queryset = queryset.filter(job_type=job_type)
        
        return queryset.order_by('-posted_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_location'] = self.request.GET.get('location', '')
        context['selected_type'] = self.request.GET.get('job_type', '')
        context['job_types'] = Job.JOB_TYPE_CHOICES
        return context


class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_detail.html'
    context_object_name = 'job'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['is_saved'] = SavedJob.objects.filter(
                user=self.request.user, job=self.object
            ).exists()
            context['has_applied'] = JobApplication.objects.filter(
                applicant=self.request.user, job=self.object
            ).exists()
        return context


class JobCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('jobs:job_list')

    def test_func(self):
        return self.request.user.role == 'recruiter'

    def form_valid(self, form):
        form.instance.posted_by = self.request.user
        messages.success(self.request, "Job posted successfully!")
        return super().form_valid(form)


class JobUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('jobs:job_list')

    def test_func(self):
        job = self.get_object()
        return self.request.user == job.posted_by

    def form_valid(self, form):
        messages.success(self.request, "Job updated successfully!")
        return super().form_valid(form)


class JobDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Job
    template_name = 'jobs/job_confirm_delete.html'
    success_url = reverse_lazy('job_list')

    def test_func(self):
        job = self.get_object()
        return self.request.user == job.posted_by

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Job deleted successfully!")
        return super().delete(request, *args, **kwargs)


from django.core.mail import send_mail
from django.conf import settings

class ApplyJobView(LoginRequiredMixin, View):
    def get(self, request, pk):
        job = get_object_or_404(Job, pk=pk)
        form = JobApplicationForm()
        return render(request, 'jobs/apply_form.html', {'job': job, 'form': form})

    def post(self, request, pk):
        job = get_object_or_404(Job, pk=pk)
        
        if JobApplication.objects.filter(job=job, applicant=request.user).exists():
            messages.warning(request, "You have already applied for this job.")
            return redirect('jobs:job_detail', pk=job.pk)

        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()

            try:
                subject = f"Application Received - {job.title}"
                message = f"""
Dear {request.user.username},

Thank you for applying to the position of **{job.title}** at {job.company}.

Your application has been successfully submitted.

Job Details:
- Company: {job.company}
- Location: {job.location}
- Applied on: {application.applied_date.strftime('%d %B, %Y')}

We will notify you once the recruiter reviews your application.

Best regards,
JobPortal Team
                """
                
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[request.user.email],
                    fail_silently=False,
                )
                print("Testing console email")
            except Exception as e:
                print(f"Email sending failed: {e}") 

            messages.success(request, "Application submitted successfully! Confirmation email sent.")
            return redirect('jobs:job_detail', pk=job.pk)
        
        return render(request, 'jobs/apply_form.html', {'job': job, 'form': form})

class SaveJobView(LoginRequiredMixin, View):
    def post(self, request, pk):
        job = get_object_or_404(Job, pk=pk)
        saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
        
        if created:
            messages.success(request, "Job saved successfully!")
        else:
            messages.info(request, "Job already saved.")
        
        return redirect('jobs:job_detail', pk=pk)


class UnsaveJobView(LoginRequiredMixin, View):
    def post(self, request, pk):
        SavedJob.objects.filter(user=request.user, job_id=pk).delete()
        messages.success(request, "Job removed from saved list.")
        return redirect('jobs:saved_jobs')


class SavedJobsView(LoginRequiredMixin, ListView):
    model = SavedJob
    template_name = 'jobs/saved_jobs.html'
    context_object_name = 'saved_jobs'

    def get_queryset(self):
        return SavedJob.objects.filter(user=self.request.user).select_related('job')


class MyApplicationsView(LoginRequiredMixin, ListView):
    model = JobApplication
    template_name = 'jobs/my_applications.html'
    context_object_name = 'applications'

    def get_queryset(self):
        return JobApplication.objects.filter(
            applicant=self.request.user
        ).select_related('job').order_by('-applied_date')