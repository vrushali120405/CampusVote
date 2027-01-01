from functools import wraps
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from .forms import CandidateForm, ElectionForm, StudentRegistrationForm
from .models import CandidateProfile, CustomUser, Election, Vote, VoterProfile

def is_admin(user):
    return user.is_superuser or user.role == 'admin'

def role_required(role):
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            allowed = is_admin(request.user) if role == 'admin' else (
                not is_admin(request.user) and request.user.role == role)
            if not allowed:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapped
    return decorator

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    data = request.POST.copy() if request.method == 'POST' else None
    if data is not None:
        email = data.get('username', '').strip()
        # Older databases may contain mixed-case emails.
        if not CustomUser.objects.filter(email=email).exists():
            matches = list(CustomUser.objects.filter(email__iexact=email).values_list('email', flat=True)[:2])
            if len(matches) == 1:
                email = matches[0]
        data['username'] = email
    form = AuthenticationForm(request, data=data)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('dashboard')
    return render(request, 'voting/login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, 'An account with this email or student ID already exists.')
        else:
            messages.success(request, 'Account created. Sign in; an administrator must approve your voting access.')
            return redirect('login')
    return render(request, 'voting/register.html', {'form': form})

@login_required
def dashboard_view(request):
    if is_admin(request.user):
        return redirect('admin_panel')
    if request.user.role == 'candidate':
        return redirect('candidate_dashboard')
    voter, _ = VoterProfile.objects.get_or_create(user=request.user)
    cast = set(Vote.objects.filter(voter=voter).values_list('election_id', flat=True))
    elections = list(Election.objects.order_by('-start_date'))
    for e in elections:
        e.cast = e.pk in cast
    return render(request, 'voting/dashboard.html', {'voter': voter, 'elections': elections,
        'open_count': sum(e.is_voting_open() for e in elections), 'cast_count': len(cast)})

@role_required('admin')
def admin_panel_view(request):
    query = request.GET.get('q', '').strip()
    role = request.GET.get('role', '')
    accounts = CustomUser.objects.select_related('voterprofile').order_by('role','first_name','email')
    if query:
        accounts = accounts.filter(Q(email__icontains=query)|Q(username__icontains=query)|Q(first_name__icontains=query)|Q(last_name__icontains=query))
    if role in ('voter','candidate','admin'):
        accounts = accounts.filter(role=role)
    return render(request, 'voting/admin_panel.html', {
        'accounts': accounts, 'q': query, 'selected_role': role,
        'student_count': CustomUser.objects.filter(role='voter',is_superuser=False).count(),
        'candidate_count': CustomUser.objects.filter(role='candidate',is_superuser=False).count(),
        'pending_count': VoterProfile.objects.filter(user__role='voter',user__is_active=True,approved=False).count(),
        'election_count': Election.objects.count(),
    })

@role_required('admin')
@require_POST
def approve_student(request, user_id):
    user = get_object_or_404(CustomUser, pk=user_id, role='voter',is_superuser=False)
    profile, _ = VoterProfile.objects.get_or_create(user=user)
    action = request.POST.get('action')
    if action not in ('approve', 'revoke'):
        messages.error(request, 'Choose a valid approval action.')
        return redirect('admin_panel')
    profile.approved = action == 'approve'
    profile.save(update_fields=['approved'])
    messages.success(request, f'Voting access updated for {user.display_name}.')
    return redirect('admin_panel')

@role_required('admin')
@require_POST
def promote_candidate_view(request):
    try:
        user_id = int(request.POST.get('user_id', ''))
    except (ValueError, TypeError):
        messages.error(request, 'Select a valid student account.')
        return redirect('admin_panel')
    user = get_object_or_404(CustomUser, pk=user_id,role='voter',is_superuser=False,is_active=True)
    profile, _ = VoterProfile.objects.get_or_create(user=user)
    if user.year_of_study not in ('3','4') or not profile.approved:
        messages.error(request, 'Only approved third- or fourth-year students can be promoted.')
    elif Vote.objects.filter(voter=profile,election__end_date__gt=timezone.now()).exists():
        messages.error(request, 'A student who has voted in an unfinished election cannot be promoted yet.')
    else:
        user.role = 'candidate'
        user.save(update_fields=['role'])
        messages.success(request, f'{user.display_name} is now a candidate.')
    return redirect('admin_panel')

@role_required('admin')
def manage_elections_view(request):
    form = ElectionForm()
    return render(request, 'voting/manage_elections.html', {'elections': Election.objects.annotate(ballots=Count('vote',distinct=True),roster=Count('candidates',distinct=True)).order_by('-start_date'), 'form': form})

@role_required('admin')
@require_POST
def create_election_view(request):
    form = ElectionForm(request.POST)
    if form.is_valid():
        with transaction.atomic():
            form.save()
        messages.success(request, 'Election created.')
        return redirect('manage_elections')
    return render(request, 'voting/manage_elections.html', {'elections': Election.objects.annotate(ballots=Count('vote',distinct=True),roster=Count('candidates',distinct=True)).order_by('-start_date'), 'form': form}, status=400)

@role_required('admin')
@require_POST
def toggle_election_status_view(request,election_id):
    election = get_object_or_404(Election,pk=election_id)
    if election.has_ended():
        messages.error(request, 'Ended elections cannot be reopened.')
    else:
        election.is_active = not election.is_active
        election.save(update_fields=['is_active'])
        messages.success(request, 'Election status updated.')
    return redirect('manage_elections')

@role_required('admin')
@require_POST
def delete_election_view(request,election_id):
    election = get_object_or_404(Election,pk=election_id)
    if Vote.objects.filter(election=election).exists():
        messages.error(request, 'Elections with ballots cannot be deleted.')
    else:
        try:
            election.delete()
        except IntegrityError:
            messages.error(request, 'This election has ballots and cannot be deleted.')
        else:
            messages.success(request, 'Empty election deleted.')
    return redirect('manage_elections')

@role_required('candidate')
def candidate_dashboard_view(request):
    profile, _ = CandidateProfile.objects.get_or_create(user=request.user)
    return render(request, 'voting/candidate_dashboard.html', {'profile': profile, 'elections': profile.elections.order_by('-start_date')})

@role_required('candidate')
def candidate_profile_view(request):
    profile, _ = CandidateProfile.objects.get_or_create(user=request.user)
    form = CandidateForm(request.POST or None,instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request,'Campaign profile updated.')
        return redirect('candidate_dashboard')
    return render(request,'voting/candidate_profile.html',{'form':form})

@role_required('voter')
def vote_view(request,election_id=None):
    if election_id is None:
        return redirect('dashboard')
    voter, _ = VoterProfile.objects.get_or_create(user=request.user)
    election = get_object_or_404(Election,pk=election_id)
    if not voter.approved:
        messages.error(request,'Administrator approval is required before voting.')
    elif not election.is_voting_open():
        messages.error(request,'Voting is not open for this election.')
    elif Vote.objects.filter(voter=voter,election=election).exists():
        messages.info(request,'You have already voted in this election.')
    else:
        candidates = election.candidates.filter(user__role='candidate',user__is_active=True).select_related('user')
        return render(request,'voting/vote.html',{'election':election,'candidates':candidates})
    return redirect('dashboard')

@role_required('voter')
@require_POST
def submit_vote_view(request):
    try:
        election_id = int(request.POST.get('election_id',''))
        candidate_id = int(request.POST.get('candidate_id',''))
    except (ValueError,TypeError):
        messages.error(request,'Select a valid candidate and election.')
        return redirect('dashboard')
    try:
        with transaction.atomic():
            election = get_object_or_404(Election.objects.select_for_update(),pk=election_id)
            voter = VoterProfile.objects.select_for_update().get(user=request.user)
            if not voter.approved or not election.is_voting_open():
                messages.error(request,'You are not eligible to vote, or voting has closed.')
                return redirect('dashboard')
            if Vote.objects.filter(voter=voter,election=election).exists():
                messages.info(request,'You have already voted in this election.')
                return redirect('dashboard')
            candidate = election.candidates.filter(pk=candidate_id,user__role='candidate',user__is_active=True).first()
            if not candidate:
                messages.error(request,'That candidate is not on this election ballot.')
                return redirect('vote_specific',election_id=election_id)
            Vote.objects.create(voter=voter,candidate=candidate,election=election)
    except VoterProfile.DoesNotExist:
        messages.error(request,'Student profile unavailable. Contact the administrator.')
    except IntegrityError:
        messages.error(request,'The ballot was not accepted. Check your voting status.')
    except OperationalError:
        messages.error(request,'The database is busy. Check your voting status and try again if needed.')
    else:
        messages.success(request,'Your ballot was recorded successfully. You cannot vote again in this election.')
    return redirect('dashboard')

@login_required
def election_results(request,election_id=None):
    elections = list(Election.objects.order_by('-start_date'))
    visible = [e for e in elections if is_admin(request.user) or e.has_ended()]
    election = get_object_or_404(Election,pk=election_id) if election_id else (visible[0] if visible else None)
    if election and not (is_admin(request.user) or election.has_ended()):
        raise PermissionDenied
    rows = []
    total = 0
    if election:
        # Include historical vote recipients even if old roster metadata was incomplete.
        rows = list(CandidateProfile.objects.filter(Q(elections=election)|Q(vote__election=election)).distinct().select_related('user').annotate(ballots=Count('vote',filter=Q(vote__election=election),distinct=True)).order_by('-ballots','user__first_name'))
        total = sum(c.ballots for c in rows)
        for c in rows:
            c.percent = round(100*c.ballots/total,1) if total else 0
            c.leading = total > 0 and c.ballots == rows[0].ballots
    return render(request,'voting/results.html',{'elections':visible,'election':election,'rows':rows,'total':total,'tie':sum(c.leading for c in rows)>1})

@login_required
def change_password_view(request):
    form = PasswordChangeForm(request.user,request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        update_session_auth_hash(request,user)
        messages.success(request,'Password changed.')
        return redirect('dashboard')
    return render(request,'voting/password.html',{'form':form})

@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')
