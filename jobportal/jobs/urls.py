# jobs/urls.py
from django.urls import path
from .views import (
    JobListView, JobDetailView, JobCreateView, JobUpdateView, 
    JobDeleteView, ApplyJobView, SaveJobView, UnsaveJobView,
    SavedJobsView, MyApplicationsView
)

app_name = 'jobs'

urlpatterns = [
 
    path('', JobListView.as_view(), name='job_list'),           
    path('jobs/<int:pk>/', JobDetailView.as_view(), name='job_detail'),
    path('jobs/create/', JobCreateView.as_view(), name='job_create'),
    path('jobs/<int:pk>/edit/', JobUpdateView.as_view(), name='job_edit'),
    path('jobs/<int:pk>/delete/', JobDeleteView.as_view(), name='job_delete'),
    path('jobs/<int:pk>/apply/', ApplyJobView.as_view(), name='apply_job'),
    path('jobs/<int:pk>/save/', SaveJobView.as_view(), name='save_job'),
    path('jobs/<int:pk>/unsave/', UnsaveJobView.as_view(), name='unsave_job'),
    path('saved/', SavedJobsView.as_view(), name='saved_jobs'),
    path('my-applications/', MyApplicationsView.as_view(), name='my_applications'),
]