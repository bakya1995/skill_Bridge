// Dashboard JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Elements
    const sidebar = document.getElementById('sidebar');
    const menuToggle = document.getElementById('menuToggle');
    const mainContent = document.querySelector('.main-content');
    const navItems = document.querySelectorAll('.nav-item[data-section]');
    const sections = document.querySelectorAll('.section');
    const editProfileBtn = document.getElementById('editProfileBtn');
    const editProfileModal = document.getElementById('editProfileModal');
    const closeModal = document.getElementById('closeModal');
    const cancelModal = document.getElementById('cancelModal');
    const editProfileForm = document.getElementById('editProfileForm');
    const searchJobsBtn = document.getElementById('searchJobsBtn');
    const jobSearchInput = document.getElementById('jobSearchInput');
    const locationFilter = document.getElementById('locationFilter');
    const typeFilter = document.getElementById('typeFilter');
    const experienceFilter = document.getElementById('experienceFilter');
    const jobsList = document.getElementById('jobsList');
    const jobsEmpty = document.getElementById('jobsEmpty');
    const notificationBtn = document.getElementById('notificationBtn');

    const csrfToken = document.querySelector('[name="csrf-token"]')?.content || '';
    const jobsApiUrl = "/api/jobs/";

    // Sidebar toggle for mobile
    if (menuToggle) {
        menuToggle.addEventListener('click', function() {
            sidebar.classList.toggle('open');
        });
    }

    // Close sidebar when clicking outside on mobile
    document.addEventListener('click', function(e) {
        if (window.innerWidth <= 768 && sidebar.classList.contains('open')) {
            if (!sidebar.contains(e.target) && !menuToggle.contains(e.target)) {
                sidebar.classList.remove('open');
            }
        }
    });

    // Navigation switching
    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            if (this.classList.contains('resume-link') || this.classList.contains('logout')) {
                return; // Let default link behavior handle these
            }
            
            e.preventDefault();
            const sectionId = this.dataset.section;
            
            // Update active states
            navItems.forEach(nav => nav.classList.remove('active'));
            this.classList.add('active');
            
            sections.forEach(section => section.classList.remove('active'));
            document.getElementById(sectionId).classList.add('active');
            
            // Close sidebar on mobile after selection
            if (window.innerWidth <= 768) {
                sidebar.classList.remove('open');
            }
            
            // Load jobs from the database when jobs section is opened
            if (sectionId === 'jobs') {
                loadJobs();
            }
        });
    });

    // Edit Profile Modal
    function openModal() {
        editProfileModal.classList.add('active');
        document.body.style.overflow = 'hidden';
        
        // Populate form with current user data
        populateEditForm();
    }

    function closeModalFn() {
        editProfileModal.classList.remove('active');
        document.body.style.overflow = '';
    }

    if (editProfileBtn) {
        editProfileBtn.addEventListener('click', openModal);
    }

    if (closeModal) {
        closeModal.addEventListener('click', closeModalFn);
    }

    if (cancelModal) {
        cancelModal.addEventListener('click', closeModalFn);
    }

    // Close modal on overlay click
    editProfileModal.addEventListener('click', function(e) {
        if (e.target === editProfileModal) {
            closeModalFn();
        }
    });

    // Close modal on Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && editProfileModal.classList.contains('active')) {
            closeModalFn();
        }
    });

    // Populate edit form with user data
    function populateEditForm() {
        const data = editProfileBtn?.dataset || {};
        document.getElementById('editFullName').value = data.fullName || '';
        document.getElementById('editEmail').value = data.email || '';
        document.getElementById('editPhone').value = data.phone || '';
        document.getElementById('editLocation').value = data.location || '';
        document.getElementById('editQualification').value = data.qualification || '';
        document.getElementById('editExperience').value = data.experience || '0';
        document.getElementById('editSkills').value = data.skills || '';
    }

    // Handle edit profile form submission
    if (editProfileForm) {
        editProfileForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="animation: spin 1s linear infinite;"><circle cx="12" cy="12" r="10" stroke-opacity="0.25"/><path d="M12 2a10 10 0 0 1 10 10"/></svg> Saving...';
            
            // Add spin animation
            const style = document.createElement('style');
            style.textContent = '@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }';
            document.head.appendChild(style);
            
            fetch(this.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => {
                if (!response.ok) throw new Error('Failed to update profile');
                return response.json();
            })
            .then(data => {
                if (!data.ok) throw new Error(data.message || 'Failed to update profile');
                showToast(data.message || 'Profile updated successfully!', 'success');
                closeModalFn();
                updateProfileDisplay(data);
            })
            .catch(error => {
                showToast('Failed to update profile. Please try again.', 'error');
                console.error(error);
            })
            .finally(() => {
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalText;
            });
        });
    }

    function updateProfileDisplay(data) {
        if (data.full_name) {
            const userNameEl = document.querySelector('.user-name');
            if (userNameEl) userNameEl.textContent = data.full_name.split(' ')[0];

            const profileName = document.querySelector('.profile-info h2');
            if (profileName) profileName.textContent = data.full_name;

            const firstNameInput = document.getElementById('editFullName');
            if (firstNameInput) firstNameInput.value = data.full_name;
        }

        const profileCard = document.querySelector('.profile-card .profile-details');
        if (profileCard) {
            const values = profileCard.querySelectorAll('.detail-value');
            if (values[0] && data.email) values[0].textContent = data.email;
            if (values[1] && data.phone) values[1].textContent = data.phone;
            if (values[2] && data.location) values[2].textContent = data.location;
        }

        const skillsEl = document.getElementById('skillsCount');
        if (skillsEl && typeof data.skills_count === 'number') skillsEl.textContent = data.skills_count;

        const avatars = document.querySelectorAll('.user-avatar, .profile-avatar');
        avatars.forEach(avatar => {
            if (avatar.src.includes('ui-avatars.com') && data.full_name) {
                avatar.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(data.full_name)}&background=3b82f6&color=fff&size=120`;
            }
        });
    }

    // Job Search (jobs come from the database via /api/jobs/)
    function loadJobs() {
        if (!jobsList) return;

        const params = new URLSearchParams();
        if (jobSearchInput?.value.trim()) params.set('q', jobSearchInput.value.trim());
        if (locationFilter?.value) params.set('location', locationFilter.value);
        if (typeFilter?.value) params.set('type', typeFilter.value);
        if (experienceFilter?.value) params.set('experience', experienceFilter.value);

        jobsList.innerHTML = '<div class="loading-state">Searching jobs...</div>';
        if (jobsEmpty) jobsEmpty.style.display = 'none';

        fetch(`${jobsApiUrl}?${params.toString()}`, {
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
            .then(response => {
                if (response.status === 401) {
                    window.location.href = '/login/';
                    throw new Error('Not authenticated');
                }
                if (!response.ok) throw new Error('Failed to load jobs');
                return response.json();
            })
            .then(data => renderJobs(data.jobs || []))
            .catch(error => {
                jobsList.innerHTML = '<div class="loading-state">Unable to load jobs. Please try again.</div>';
                console.error(error);
            });
    }

    if (searchJobsBtn) {
        searchJobsBtn.addEventListener('click', loadJobs);
    }

    if (jobSearchInput) {
        jobSearchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                loadJobs();
            }
        });
    }

    [locationFilter, typeFilter, experienceFilter].forEach(filter => {
        if (filter) filter.addEventListener('change', loadJobs);
    });

    function escapeHtml(value) {
        return String(value ?? '').replace(/[&<>"']/g, char => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        }[char]));
    }

    function renderJobs(jobs) {
        if (!jobsList) return;

        if (jobs.length === 0) {
            jobsList.innerHTML = '';
            if (jobsEmpty) jobsEmpty.style.display = 'flex';
            return;
        }

        if (jobsEmpty) jobsEmpty.style.display = 'none';

        jobsList.innerHTML = jobs.map(job => {
            const skills = (job.skills || []).slice(0, 4).map(skill => `<span class="skill-tag">${escapeHtml(skill)}</span>`).join('');
            return `
            <div class="job-card" data-job-id="${job.id}">
                <div class="job-card-company">${escapeHtml(job.company.charAt(0))}</div>
                <div class="job-card-info">
                    <h3 class="job-card-title">${escapeHtml(job.title)}</h3>
                    <p class="job-card-subtitle">${escapeHtml(job.company)}</p>
                    <div class="job-card-meta">
                        <span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg> ${escapeHtml(job.location)}</span>
                        <span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg> ${escapeHtml(job.type)}</span>
                        <span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/></svg> ${escapeHtml(job.experience)}</span>
                        <span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> ${escapeHtml(job.salary)}</span>
                    </div>
                    <div class="job-skills">${skills}</div>
                    <span class="job-posted">Posted ${escapeHtml(job.posted)}</span>
                </div>
                <div class="job-card-actions">
                    <button class="btn btn-primary btn-sm" ${job.applied ? 'disabled' : ''} onclick="applyToJob(${job.id}, this)">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
                        ${job.applied ? 'Applied' : 'Apply'}
                    </button>
                    <button class="btn btn-outline btn-sm ${job.saved ? 'saved' : ''}" onclick="saveJob(${job.id}, this)">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>
                        ${job.saved ? 'Saved' : 'Save'}
                    </button>
                </div>
            </div>
        `;
        }).join('');
    }

    function postJobAction(url, button, countId) {
        if (!button) return;
        const originalText = button.innerHTML;
        button.disabled = true;
        button.textContent = 'Working...';

        fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
            .then(response => {
                if (response.status === 401) {
                    window.location.href = '/login/';
                    throw new Error('Not authenticated');
                }
                if (!response.ok) throw new Error('Request failed');
                return response.json();
            })
            .then(data => {
                if (!data.ok) throw new Error(data.message || 'Request failed');
                showToast(data.message, data.duplicate ? 'info' : 'success');
                const countEl = document.getElementById(countId);
                if (countEl && typeof data.count === 'number') countEl.textContent = data.count;

                if (countId === 'applicationsCount') {
                    button.disabled = true;
                    button.innerHTML = originalText.replace(/Apply/, 'Applied');
                } else {
                    button.classList.toggle('saved', data.saved);
                    button.innerHTML = originalText.replace(/Save\s*$/, data.saved ? 'Saved' : 'Save');
                }
            })
            .catch(error => {
                showToast('Something went wrong. Please try again.', 'error');
                button.innerHTML = originalText;
                button.disabled = false;
                console.error(error);
            })
            .finally(() => {
                if (countId === 'savedJobsCount') button.disabled = false;
            });
    }

    window.applyToJob = function(jobId, button) {
        postJobAction(`/jobs/${jobId}/apply/`, button, 'applicationsCount');
    };

    window.saveJob = function(jobId, button) {
        postJobAction(`/jobs/${jobId}/save/`, button, 'savedJobsCount');
    };

    // Notification button
    if (notificationBtn) {
        notificationBtn.addEventListener('click', function() {
            const count = document.getElementById('applicationsCount')?.textContent || '0';
            showToast(`You have ${count} job application${count === '1' ? '' : 's'}`, 'info');
        });
    }

    // Toast notification system
    function showToast(message, type = 'info') {
        // Remove existing toasts
        const existingToasts = document.querySelectorAll('.toast');
        existingToasts.forEach(toast => toast.remove());
        
        const toast = document.createElement('div');
        toast.className = `toast alert alert-${type}`;
        toast.style.cssText = `
            position: fixed;
            bottom: 24px;
            right: 24px;
            z-index: 1000;
            min-width: 300px;
            max-width: 400px;
            box-shadow: var(--shadow-xl);
            animation: slideInRight 0.3s ease;
        `;
        toast.innerHTML = message;
        
        // Add animation styles
        if (!document.getElementById('toast-styles')) {
            const style = document.createElement('style');
            style.id = 'toast-styles';
            style.textContent = `
                @keyframes slideInRight {
                    from { opacity: 0; transform: translateX(100px); }
                    to { opacity: 1; transform: translateX(0); }
                }
                @keyframes slideOutRight {
                    from { opacity: 1; transform: translateX(0); }
                    to { opacity: 0; transform: translateX(100px); }
                }
            `;
            document.head.appendChild(style);
        }
        
        document.body.appendChild(toast);
        
        // Auto remove after 4 seconds
        setTimeout(() => {
            toast.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    }

    // Initialize - load jobs from the database if jobs section is active
    if (document.getElementById('jobs')?.classList.contains('active')) {
        loadJobs();
    }
});

// Handle window resize
window.addEventListener('resize', function() {
    const sidebar = document.getElementById('sidebar');
    if (window.innerWidth > 768 && sidebar.classList.contains('open')) {
        sidebar.classList.remove('open');
    }
});