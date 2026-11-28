"""
URL configuration for proj4 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app4 import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('hii/', views.hii),
    path('', views.index2),
    path('signup/', views.signup, name='signup'),
    path('skildev/', views.skildev),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('employer/', views.employer, name='employer'),
    path('employeepro/', views.employeepro, name='employeepro'),
    path('api/jobs/', views.jobs_api, name='jobs_api'),
    path('jobs/<int:job_id>/apply/', views.apply_to_job, name='apply_to_job'),
    path('jobs/<int:job_id>/save/', views.save_job, name='save_job'),
    path('popup/', views.popup, name='popup'),
    path('resumeformet/', views.resumeformet, name='resumeformet'),
    path('resume/preview/', views.resume_preview, name='resume_preview'),
    path('employee/', views.employee, name='employee'),
]
