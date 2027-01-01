from datetime import timedelta
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.conf import settings
from django.utils import timezone
from voting.models import CustomUser, CandidateProfile, VoterProfile, Vote, Election

class Command(BaseCommand):
    help = 'Create local demo accounts and a current election; refuses to overwrite existing accounts.'
    def add_arguments(self, parser):
        parser.add_argument('--if-empty', action='store_true', help='Skip demo creation when data already exists.')

    @transaction.atomic
    def handle(self,*args,**options):
        if not settings.DEBUG:
            raise CommandError('Demo accounts are for local development only.')
        accounts = [
            ('admin','admin@campus.example','Campus','Admin','admin','4','CSE'),
            ('student1','student1@campus.example','Ananya','Patil','voter','3','CSE'),
            ('student2','student2@campus.example','Rohan','Sharma','voter','2','ECE'),
            ('student3','student3@campus.example','Meera','Joshi','voter','4','ME'),
            ('candidate1','candidate1@campus.example','Aarav','Deshmukh','candidate','4','CSE'),
            ('candidate2','candidate2@campus.example','Isha','Kulkarni','candidate','3','ECE'),
            ('candidate3','candidate3@campus.example','Kabir','Rao','candidate','4','ME'),
        ]
        if CustomUser.objects.exists() or Election.objects.exists():
            if options['if_empty']:
                self.stdout.write('Existing accounts or elections found; demo setup skipped.')
                return
            raise CommandError('Demo setup requires an empty database. Existing data was not changed.')
        candidates = []
        campaigns = [
            ('A campus that listens','Organize monthly student forums, extend library hours and improve academic support.'),
            ('Opportunity for everyone','Expand mentoring, accessible events and career preparation workshops.'),
            ('Build a stronger community','Create more clubs, improve sports facilities and support student-led initiatives.'),
        ]
        for username,email,first,last,role,year,branch in accounts:
            user = CustomUser.objects.create_user(username=username,email=email,password='CampusDemo!2027',first_name=first,last_name=last,role=role,year_of_study=year,branch=branch,is_superuser=role=='admin',is_staff=role=='admin')
            if role == 'voter':
                VoterProfile.objects.filter(user=user).update(approved=username!='student3')
            if role == 'candidate':
                profile = CandidateProfile.objects.get(user=user)
                profile.slogan, profile.manifesto = campaigns[len(candidates)]
                profile.save()
                candidates.append(profile)
        now = timezone.now()
        election = Election.objects.create(name='Student Council Election',start_date=now-timedelta(hours=1),end_date=now+timedelta(days=30),is_active=True)
        election.candidates.set(candidates)
        self.stdout.write(self.style.SUCCESS('Demo setup complete. All demo passwords: CampusDemo!2027'))
