from datetime import timedelta
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.core.management import call_command
from django.core.management.base import CommandError
from .models import CustomUser, VoterProfile, CandidateProfile, Election, Vote

class PortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = CustomUser.objects.create_user(email='admin@test.example',username='admin',password='StrongTest!2027',role='admin',is_staff=True,is_superuser=True)
        cls.student = CustomUser.objects.create_user(email='student@test.example',username='student',password='StrongTest!2027',year_of_study='3')
        cls.other = CustomUser.objects.create_user(email='other@test.example',username='other',password='StrongTest!2027',year_of_study='2')
        cls.candidate_user = CustomUser.objects.create_user(email='candidate@test.example',username='candidate',password='StrongTest!2027',role='candidate',year_of_study='4')
        cls.candidate = CandidateProfile.objects.get(user=cls.candidate_user)
        cls.second_candidate = CandidateProfile.objects.get(user=CustomUser.objects.create_user(email='second@test.example',username='second',password='StrongTest!2027',role='candidate'))
        cls.voter = VoterProfile.objects.get(user=cls.student)
        cls.voter.approved = True
        cls.voter.save()
        now = timezone.now()
        cls.election = Election.objects.create(name='Open council',start_date=now-timedelta(hours=1),end_date=now+timedelta(hours=1))
        cls.election.candidates.add(cls.candidate)
        cls.closed = Election.objects.create(name='Past council',start_date=now-timedelta(days=2),end_date=now-timedelta(days=1))
        cls.closed.candidates.add(cls.candidate)
        cls.future = Election.objects.create(name='Future council',start_date=now+timedelta(days=1),end_date=now+timedelta(days=2))
        cls.future.candidates.add(cls.candidate)

    def post_ballot(self,election=None,candidate=None):
        return self.client.post(reverse('submit_vote'),{'election_id':(election or self.election).pk,'candidate_id':(candidate or self.candidate).pk})

    def test_login_and_logout(self):
        self.assertEqual(self.client.get(reverse('login')).status_code,200)
        bad = self.client.post(reverse('login'),{'username':self.student.email,'password':'wrong'})
        self.assertContains(bad,'Please enter a correct')
        self.assertRedirects(self.client.post(reverse('login'),{'username':self.student.email.upper(),'password':'StrongTest!2027'}),reverse('dashboard'))
        self.assertEqual(self.client.get(reverse('logout')).status_code,405)
        self.assertRedirects(self.client.post(reverse('logout')),reverse('login'))
        self.assertRedirects(self.client.get(reverse('dashboard')),reverse('login')+'?next=/dashboard/')

    def test_register_valid_and_role_not_injectable(self):
        response=self.client.post(reverse('register'),{'first_name':'New','last_name':'Student','username':'newid','email':'NEW@test.example','branch':'CSE','year_of_study':'3','password1':'UniquePass!74','password2':'UniquePass!74','role':'admin'})
        self.assertRedirects(response,reverse('login'))
        user=CustomUser.objects.get(email='new@test.example')
        self.assertEqual(user.role,'voter')
        self.assertTrue(user.check_password('UniquePass!74'))
        self.assertFalse(user.voterprofile.approved)

    def test_register_duplicate_and_invalid(self):
        data={'first_name':'New','username':'new','email':self.student.email.upper(),'branch':'CSE','year_of_study':'3','password1':'UniquePass!74','password2':'UniquePass!74'}
        self.assertContains(self.client.post(reverse('register'),data),'already registered')
        data['email']='unique@test.example'
        data['year_of_study']='9'
        self.assertEqual(self.client.post(reverse('register'),data).status_code,200)
        self.assertFalse(CustomUser.objects.filter(email=data['email']).exists())

    def test_student_ballot_and_duplicate(self):
        self.client.force_login(self.student)
        self.assertContains(self.client.get(reverse('vote_specific',args=[self.election.pk])),self.candidate.user.display_name)
        self.assertRedirects(self.post_ballot(),reverse('dashboard'))
        self.post_ballot()
        self.assertEqual(Vote.objects.filter(election=self.election).count(),1)
        self.assertContains(self.client.get(reverse('dashboard')),'Ballot recorded')

    def test_database_unique_vote_constraint(self):
        Vote.objects.create(voter=self.voter,election=self.election,candidate=self.candidate)
        with self.assertRaises(IntegrityError),transaction.atomic():
            Vote.objects.create(voter=self.voter,election=self.election,candidate=self.candidate)

    def test_student_multiple_elections(self):
        self.client.force_login(self.student)
        self.post_ballot()
        self.future.start_date=timezone.now()-timedelta(minutes=1)
        self.future.save()
        self.post_ballot(self.future)
        self.assertEqual(Vote.objects.filter(voter=self.voter).count(),2)

    def test_outside_window_or_paused(self):
        self.client.force_login(self.student)
        self.post_ballot(self.closed)
        self.post_ballot(self.future)
        self.election.is_active=False
        self.election.save()
        self.post_ballot()
        self.assertFalse(Vote.objects.exists())

    def test_candidate_not_on_ballot(self):
        self.client.force_login(self.student)
        self.post_ballot(candidate=self.second_candidate)
        self.assertFalse(Vote.objects.exists())

    def test_pending_student_cannot_vote(self):
        self.client.force_login(self.other)
        self.post_ballot()
        self.assertFalse(Vote.objects.exists())

    def test_role_restrictions(self):
        for user in [self.student,self.candidate_user]:
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse('admin_panel')).status_code,403)
            self.assertEqual(self.client.post(reverse('toggle_election',args=[self.election.pk])).status_code,403)
        self.assertEqual(self.post_ballot().status_code,403)
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse('candidate_profile')).status_code,403)

    def test_post_only_admin_mutations_and_csrf(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('delete_election',args=[self.election.pk])).status_code,405)
        self.assertEqual(self.client.get(reverse('toggle_election',args=[self.election.pk])).status_code,405)
        c=Client(enforce_csrf_checks=True);c.force_login(self.admin)
        self.assertEqual(c.post(reverse('toggle_election',args=[self.election.pk])).status_code,403)

    def test_admin_directory_and_approval(self):
        self.client.force_login(self.admin)
        response=self.client.get(reverse('admin_panel'))
        self.assertContains(response,self.other.email)
        self.client.post(reverse('approve_student',args=[self.other.pk]),{'action':'approve'})
        self.other.voterprofile.refresh_from_db()
        self.assertTrue(self.other.voterprofile.approved)
        self.client.post(reverse('approve_student',args=[self.other.pk]),{'action':'revoke'})
        self.other.voterprofile.refresh_from_db()
        self.assertFalse(self.other.voterprofile.approved)

    def test_promotion_enforces_year_and_approval(self):
        self.client.force_login(self.admin)
        self.client.post(reverse('promote_candidate'),{'user_id':self.other.pk})
        self.other.refresh_from_db()
        self.assertEqual(self.other.role,'voter')
        self.client.post(reverse('promote_candidate'),{'user_id':self.student.pk})
        self.student.refresh_from_db()
        self.assertEqual(self.student.role,'candidate')
        self.assertTrue(CandidateProfile.objects.filter(user=self.student).exists())

    def test_election_create_and_invalid_dates(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('manage_elections')).status_code,200)
        data={'name':'Bad','start_date':'2030-01-03T10:00','end_date':'2030-01-01T10:00','is_active':'on','candidates':[self.candidate.pk]}
        self.assertEqual(self.client.post(reverse('create_election'),data).status_code,400)
        data['name']='Good';data['end_date']='2030-01-04T10:00'
        self.assertRedirects(self.client.post(reverse('create_election'),data),reverse('manage_elections'))
        self.assertEqual(Election.objects.get(name='Good').candidates.count(),1)

    def test_election_with_votes_cannot_be_deleted(self):
        Vote.objects.create(voter=self.voter,candidate=self.candidate,election=self.election)
        self.client.force_login(self.admin)
        self.client.post(reverse('delete_election',args=[self.election.pk]))
        self.assertTrue(Election.objects.filter(pk=self.election.pk).exists())
        self.client.post(reverse('delete_election',args=[self.future.pk]))
        self.assertFalse(Election.objects.filter(pk=self.future.pk).exists())

    def test_candidate_campaign_and_no_live_results(self):
        self.client.force_login(self.candidate_user)
        self.assertEqual(self.client.get(reverse('candidate_dashboard')).status_code,200)
        self.client.post(reverse('candidate_profile'),{'slogan':'A better campus','manifesto':'More spaces to study'})
        self.candidate.refresh_from_db()
        self.assertEqual(self.candidate.slogan,'A better campus')
        self.assertEqual(self.client.get(reverse('election_results_specific',args=[self.election.pk])).status_code,403)
        self.assertEqual(self.client.get(reverse('election_results_specific',args=[self.closed.pk])).status_code,200)

    def test_results_election_specific_and_visible(self):
        Vote.objects.create(voter=self.voter,candidate=self.candidate,election=self.election)
        self.client.force_login(self.admin)
        response=self.client.get(reverse('election_results_specific',args=[self.election.pk]))
        self.assertEqual(response.context['total'],1)
        self.assertEqual(response.context['rows'][0].percent,100)
        response=self.client.get(reverse('election_results_specific',args=[self.closed.pk]))
        self.assertEqual(response.context['total'],0)
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse('election_results_specific',args=[self.election.pk])).status_code,403)

    def test_system_admin_pages_and_password_change(self):
        self.client.force_login(self.admin)
        for url in ['/admin/','/admin/voting/customuser/','/admin/voting/customuser/add/','/admin/voting/vote/','/admin/voting/election/']:
            self.assertEqual(self.client.get(url).status_code,200)
        self.client.force_login(self.student)
        self.assertRedirects(self.client.post(reverse('change_password'),{'old_password':'StrongTest!2027','new_password1':'NewUnique!2027','new_password2':'NewUnique!2027'}),reverse('dashboard'))
        self.student.refresh_from_db();self.assertTrue(self.student.check_password('NewUnique!2027'))

    def test_seed_wont_overwrite_real_data(self):
        with self.assertRaises(CommandError):
            call_command('create_sample_data')

    def test_no_get_vote_submission(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse('submit_vote')).status_code,405)

    def test_malformed_admin_and_ballot_requests(self):
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.post(reverse('promote_candidate'),{'user_id':'bad'}),reverse('admin_panel'))
        self.client.post(reverse('approve_student',args=[self.student.pk]),{'action':'bad'})
        self.voter.refresh_from_db()
        self.assertTrue(self.voter.approved)
        self.client.force_login(self.student)
        self.assertRedirects(self.client.post(reverse('submit_vote'),{'election_id':'bad','candidate_id':'bad'}),reverse('dashboard'))
        self.assertFalse(Vote.objects.exists())

    def test_superuser_creation_and_legacy_lock(self):
        owner=CustomUser.objects.create_superuser(email='owner@test.example',username='owner',password='OwnerTest!2027')
        self.assertEqual(owner.role,'admin')
        self.client.force_login(owner)
        self.assertEqual(self.client.get(reverse('admin_panel')).status_code,200)
        with self.assertRaises(CommandError):
            call_command('secure_legacy_accounts')
        call_command('secure_legacy_accounts',confirm=True)
        owner.refresh_from_db()
        self.assertFalse(owner.has_usable_password())
        self.assertEqual(Election.objects.count(),3)

    def test_django_owner_can_add_users(self):
        self.client.force_login(self.admin)
        response=self.client.post('/admin/voting/customuser/add/',{
            'username':'newstaff','email':'newstaff@test.example','first_name':'New','last_name':'Staff',
            'role':'candidate','branch':'CSE','year_of_study':'4','password1':'NewCandidate!2027',
            'password2':'NewCandidate!2027','is_active':'on','usable_password':'true','_save':'Save'
        })
        self.assertEqual(response.status_code,302, response.context['adminform'].form.errors if response.status_code != 302 else '')
        created=CustomUser.objects.get(email='newstaff@test.example')
        self.assertTrue(created.check_password('NewCandidate!2027'))
        self.assertTrue(CandidateProfile.objects.filter(user=created).exists())
