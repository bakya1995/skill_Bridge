from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone
from django.utils.timesince import timesince
from datetime import datetime
import re
from .models import Login, Employee, Employer, Job, JobApplication, SavedJob, Resume

EMPLOYER_FIELDS = (
    'company_name',
    'industry_type',
    'office_address',
    'contact_name',
    'contact_number',
    'office_email',
    'gst_number',
)

JOB_FIELDS = (
    'title',
    'vacancy',
    'experience',
    'location',
    'skills',
    'salary_range',
    'job_type',
    'description',
)

RESUME_FIELDS = (
    'full_name',
    'father_name',
    'address',
    'contact',
    'email',
    'qualification',
    'academic_detail',
    'experience',
    'career_objective',
    'place',
    'signature',
)

LANGUAGE_CHOICES = ('Tamil', 'English', 'Hindi', 'Telugu', 'Kannada', 'Malayalam', 'Other')


def hii(request):
    return JsonResponse({"message": "Hello World!"})


def index2(request):
    return render(request, "index2.html")


def signup(request):
    if request.method == "POST":
        name = request.POST.get('name')
        mobile = request.POST.get('mobile_no')
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role')
        if User.objects.filter(username=mobile).exists():
            messages.error(request, "Mobile number already registered")
        else:
            user = User.objects.create_user(username=mobile, email=email, password=password, first_name=name)
            Login.objects.create(user=user, name=name, mobile_no=mobile, email=email, role=role)
            auth_login(request, user)
            messages.success(request, "Account created successfully")
            if role == 'Employer':
                return redirect('employer')
            return redirect('employee')
    return render(request, "signup.html")


def skildev(request):
    return render(request, "skildev.html")


def login_view(request):
    if request.method == "POST":
        mobile = request.POST.get('mobile_no')
        password = request.POST.get('password')
        user = authenticate(request, username=mobile, password=password)
        if user:
            auth_login(request, user)
            profile = getattr(user, 'profile', None)
            if (profile and profile.role == 'Employer') or Employer.objects.filter(user=user).exists():
                return redirect('popup')
            return redirect('employeepro')
        else:
            messages.error(request, "Invalid credentials")
    return render(request, "login.html")


def employer(request):
    if not request.user.is_authenticated:
        return redirect('login')

    profile = Employer.objects.filter(user=request.user).first()

    if request.method == "POST":
        values = {field: (request.POST.get(field) or '').strip() for field in EMPLOYER_FIELDS}
        required = [field for field in EMPLOYER_FIELDS if field != 'gst_number']
        if any(not values[field] for field in required):
            messages.error(request, "Please fill in all required fields.")
            return render(request, "employer.html", {'employer': profile, 'form_values': values})

        if profile is None:
            profile = Employer(user=request.user, **values)
        else:
            for field, value in values.items():
                setattr(profile, field, value)
        profile.save()
        messages.success(request, "Company profile saved successfully.")
        return redirect('popup')

    values = {field: getattr(profile, field) for field in EMPLOYER_FIELDS} if profile else {}
    return render(request, "employer.html", {'employer': profile, 'form_values': values})


def _user_applications(user):
    query = Q(user=user)
    if user.email:
        query |= Q(applicant_email__iexact=user.email)
    return JobApplication.objects.filter(query)


def employeepro(request):
    if not request.user.is_authenticated:
        return redirect('login')
    employee = Employee.objects.filter(user=request.user).first()
    applications = _user_applications(request.user)
    applications_count = applications.count()
    interviews_count = applications.filter(status='selected').count()
    saved_jobs_count = SavedJob.objects.filter(user=request.user).count()
    skills = [skill.strip() for skill in (employee.skills or '').split(',') if skill.strip()] if employee else []
    return render(request, "employeepro.html", {
        "user": request.user,
        "employee": employee,
        "applications_count": applications_count,
        "interviews_count": interviews_count,
        "saved_jobs_count": saved_jobs_count,
        "skills_count": len(skills),
    })


def _matches_experience(text, choice):
    if not choice:
        return True
    numbers = [int(number) for number in re.findall(r'\d+', text or '')]
    years = numbers[0] if numbers else 0
    ranges = {'0-1': (0, 1), '1-3': (1, 3), '3-5': (3, 5), '5+': (5, 100)}
    low, high = ranges.get(choice, (0, 100))
    return low <= years <= high


def jobs_api(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    jobs = Job.objects.select_related('employer').order_by('-created_at')

    query = (request.GET.get('q') or '').strip()
    location = (request.GET.get('location') or '').strip()
    job_type = (request.GET.get('type') or '').strip()
    experience = (request.GET.get('experience') or '').strip()

    if query:
        jobs = jobs.filter(
            Q(title__icontains=query)
            | Q(skills__icontains=query)
            | Q(description__icontains=query)
            | Q(employer__company_name__icontains=query)
        )
    if location:
        if location.lower() == 'remote':
            jobs = jobs.filter(location__icontains='remote')
        else:
            jobs = jobs.filter(location__icontains=location)
    if job_type:
        jobs = jobs.filter(job_type=job_type)
    if experience:
        jobs = [job for job in jobs if _matches_experience(job.experience, experience)]

    applied_ids = set(_user_applications(request.user).values_list('job_id', flat=True))
    saved_ids = set(SavedJob.objects.filter(user=request.user).values_list('job_id', flat=True))

    results = []
    for job in jobs:
        skills = [skill.strip() for skill in (job.skills or '').split(',') if skill.strip()]
        results.append({
            'id': job.id,
            'title': job.title,
            'company': job.employer.company_name,
            'location': job.location or 'Not specified',
            'type': job.job_type,
            'experience': job.experience,
            'salary': job.salary_range,
            'skills': skills[:6],
            'posted': f'{timesince(job.created_at)} ago',
            'applied': job.id in applied_ids,
            'saved': job.id in saved_ids,
        })
    return JsonResponse({'jobs': results})


def apply_to_job(request, job_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    job = get_object_or_404(Job, pk=job_id)
    employee = Employee.objects.filter(user=request.user).first()
    profile = getattr(request.user, 'profile', None)
    name = employee.full_name if employee else ((profile.name if profile else '') or request.user.first_name or request.user.username)
    email = employee.email if employee else request.user.email

    existing = _user_applications(request.user).filter(job=job).first()
    if employee and not existing:
        existing = JobApplication.objects.filter(job=job, applicant=employee).first()
    if existing:
        if existing.user_id is None:
            existing.user = request.user
            existing.applicant = employee
            existing.save(update_fields=['user', 'applicant'])
        count = _user_applications(request.user).count()
        return JsonResponse({'ok': True, 'applied': True, 'duplicate': True, 'count': count, 'message': 'You already applied for this job.'})

    JobApplication.objects.create(user=request.user, job=job, applicant=employee, applicant_name=name, applicant_email=email)
    count = _user_applications(request.user).count()
    return JsonResponse({'ok': True, 'applied': True, 'count': count, 'message': 'Application submitted.'})


def save_job(request, job_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    job = get_object_or_404(Job, pk=job_id)
    saved = SavedJob.objects.filter(user=request.user, job=job).first()
    if saved:
        saved.delete()
        count = SavedJob.objects.filter(user=request.user).count()
        return JsonResponse({'ok': True, 'saved': False, 'count': count, 'message': 'Job removed from saved jobs.'})

    SavedJob.objects.create(user=request.user, job=job)
    count = SavedJob.objects.filter(user=request.user).count()
    return JsonResponse({'ok': True, 'saved': True, 'count': count, 'message': 'Job saved.'})


def _employer_for(request):
    if not request.user.is_authenticated:
        return None
    return Employer.objects.filter(user=request.user).first()


def _get_job(profile, post_data):
    try:
        job_id = int(post_data.get('job_id'))
    except (TypeError, ValueError):
        return None
    return Job.objects.filter(pk=job_id, employer=profile).first()


def _get_application(profile, post_data):
    try:
        application_id = int(post_data.get('application_id'))
    except (TypeError, ValueError):
        return None
    return JobApplication.objects.filter(pk=application_id, job__employer=profile).first()


def popup(request):
    profile = _employer_for(request)
    if profile is None:
        return redirect('login') if not request.user.is_authenticated else redirect('employer')

    if request.method == "POST":
        action = request.POST.get('action', 'create')

        if action in ('create', 'update'):
            values = {field: (request.POST.get(field) or '').strip() for field in JOB_FIELDS}
            required = [field for field in JOB_FIELDS if field not in ('job_type', 'location')]
            if any(not values[field] for field in required):
                messages.error(request, "Please fill in all job details.")
                return redirect('popup')
            try:
                values['vacancy'] = int(values['vacancy'])
                if values['vacancy'] < 1:
                    raise ValueError
            except ValueError:
                messages.error(request, "Vacancy must be a positive number.")
                return redirect('popup')
            if values['job_type'] not in dict(Job.JOB_TYPES):
                values['job_type'] = 'Full-time'

            if action == 'update':
                job = _get_job(profile, request.POST)
                if job is None:
                    messages.error(request, "Job not found.")
                    return redirect('popup')
                for field, value in values.items():
                    setattr(job, field, value)
                job.save()
                messages.success(request, "Job updated successfully.")
            else:
                Job.objects.create(employer=profile, **values)
                messages.success(request, "Job posted successfully.")

        elif action == 'delete':
            job = _get_job(profile, request.POST)
            if job is None:
                messages.error(request, "Job not found.")
            else:
                job.delete()
                messages.success(request, "Job deleted successfully.")

        elif action == 'add_application':
            job = _get_job(profile, request.POST)
            name = (request.POST.get('applicant_name') or '').strip()
            email = (request.POST.get('applicant_email') or '').strip()
            if job is None:
                messages.error(request, "Job not found.")
            elif not name:
                messages.error(request, "Applicant name is required.")
            else:
                JobApplication.objects.create(job=job, applicant_name=name, applicant_email=email)
                messages.success(request, "Applicant added successfully.")

        elif action == 'update_application':
            application = _get_application(profile, request.POST)
            status = request.POST.get('status')
            if application is None:
                messages.error(request, "Application not found.")
            elif status not in dict(JobApplication.STATUS_CHOICES):
                messages.error(request, "Invalid application status.")
            else:
                application.status = status
                application.save()
                messages.success(request, "Application status updated.")

        else:
            messages.error(request, "Unknown action.")

        return redirect('popup')

    jobs = Job.objects.filter(employer=profile).annotate(
        application_count=Count('applications')
    ).order_by('-created_at', '-id')
    applications = JobApplication.objects.filter(job__employer=profile).select_related('job').order_by('-applied_at')
    counts = JobApplication.objects.filter(job__employer=profile).aggregate(
        selected=Count('id', filter=Q(status='selected')),
        rejected=Count('id', filter=Q(status='rejected')),
        cancelled=Count('id', filter=Q(status='cancelled')),
    )
    stats = {
        'total_jobs': jobs.count(),
        'selected': counts['selected'],
        'rejected': counts['rejected'],
        'cancelled': counts['cancelled'],
    }
    return render(request, "popup.html", {
        'employer': profile,
        'jobs': jobs,
        'applications': applications,
        'stats': stats,
    })


def _parse_date(value):
    try:
        return datetime.strptime(value, '%Y-%m-%d').date() if value else None
    except ValueError:
        return None


def _resume_defaults(request):
    user = request.user
    employee = Employee.objects.filter(user=user).first()
    profile = getattr(user, 'profile', None)
    experience = ''
    if employee:
        experience = employee.skills or ''
        if employee.experience:
            experience = f'{employee.experience} years — {experience}' if experience else f'{employee.experience} years'
    return {
        'full_name': user.first_name or (employee.full_name if employee else ''),
        'father_name': '',
        'date_of_birth': '',
        'address': employee.location if employee else '',
        'contact': (profile.mobile_no if profile else '') or (employee.phone if employee else ''),
        'email': user.email or (employee.email if employee else ''),
        'qualification': employee.qualification if employee else '',
        'academic_detail': '',
        'experience': experience,
        'career_objective': '',
        'place': '',
        'declaration_date': timezone.localdate().isoformat(),
        'signature': user.first_name or '',
    }


def resumeformet(request):
    if not request.user.is_authenticated:
        return redirect('login')

    resume = Resume.objects.filter(user=request.user).first()

    if request.method == "POST":
        values = {field: (request.POST.get(field) or '').strip() for field in RESUME_FIELDS}
        languages = [lang for lang in request.POST.getlist('languages') if lang in LANGUAGE_CHOICES]
        values['languages'] = ', '.join(languages)
        values['date_of_birth'] = _parse_date((request.POST.get('date_of_birth') or '').strip())
        values['declaration_date'] = _parse_date((request.POST.get('declaration_date') or '').strip())

        if not values['full_name'] or not values['email']:
            messages.error(request, "Name and email are required.")
            return render(request, "resumeformet.html", {
                'resume': resume,
                'values': values,
                'language_choices': LANGUAGE_CHOICES,
                'selected_languages': languages,
            })

        if resume is None:
            resume = Resume(user=request.user, **values)
        else:
            for field, value in values.items():
                setattr(resume, field, value)
        resume.save()
        messages.success(request, "Resume saved successfully.")

        if request.POST.get('action') == 'preview':
            return redirect('resume_preview')
        return redirect('resumeformet')

    if resume:
        values = {field: getattr(resume, field) for field in RESUME_FIELDS}
        for field in ('date_of_birth', 'declaration_date'):
            date_value = getattr(resume, field)
            values[field] = date_value.isoformat() if date_value else ''
        selected_languages = [lang.strip() for lang in resume.languages.split(',') if lang.strip()]
    else:
        values = _resume_defaults(request)
        selected_languages = []

    return render(request, "resumeformet.html", {
        'resume': resume,
        'values': values,
        'language_choices': LANGUAGE_CHOICES,
        'selected_languages': selected_languages,
    })


def resume_preview(request):
    if not request.user.is_authenticated:
        return redirect('login')
    resume = Resume.objects.filter(user=request.user).first()
    if resume is None:
        messages.info(request, "Save your resume first to preview it.")
        return redirect('resumeformet')
    return render(request, "resume_preview.html", {'resume': resume})


def employee(request):
    if not request.user.is_authenticated:
        return redirect('login')

    employee = Employee.objects.filter(user=request.user).first()

    if request.method == "POST":
        full_name = (request.POST.get('full_name') or '').strip()
        email = (request.POST.get('email') or '').strip()
        phone = (request.POST.get('phone') or '').strip()
        location = (request.POST.get('location') or '').strip()
        qualification = (request.POST.get('qualification') or '').strip()
        experience = request.POST.get('experience') or 0
        skills = (request.POST.get('skills') or '').strip()
        resume = request.FILES.get('resume')

        try:
            experience = int(experience)
        except ValueError:
            experience = 0

        defaults = {
            'full_name': full_name or request.user.first_name or request.user.username,
            'email': email or request.user.email,
            'phone': phone,
            'location': location,
            'qualification': qualification,
            'skills': skills,
            'experience': experience,
        }
        if resume:
            defaults['resume'] = resume

        employee, _ = Employee.objects.update_or_create(user=request.user, defaults=defaults)
        if full_name:
            request.user.first_name = full_name
        if email:
            request.user.email = email
        request.user.save()
        Login.objects.filter(user=request.user).update(email=email or request.user.email, name=full_name or request.user.first_name)

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'ok': True,
                'message': 'Profile updated successfully.',
                'full_name': employee.full_name,
                'email': employee.email,
                'phone': employee.phone,
                'location': employee.location,
                'skills_count': len([skill for skill in skills.split(',') if skill.strip()]),
            })

        messages.success(request, "Profile saved successfully")
        return redirect('employeepro')

    return render(request, "employee.html", {'employee': employee})


def logout_view(request):
    logout(request)
    return redirect('login')
