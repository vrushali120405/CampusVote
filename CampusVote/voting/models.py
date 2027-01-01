from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class CustomUser(AbstractUser):
    ROLE_CHOICES = [('voter', 'Student'), ('candidate', 'Candidate'), ('admin', 'Administrator')]
    BRANCH_CHOICES = [('CSE', 'Computer Science'), ('ECE', 'Electronics and Communication'),
                      ('ME', 'Mechanical'), ('CE', 'Civil'), ('EE', 'Electrical')]
    YEAR_CHOICES = [('1', 'First Year'), ('2', 'Second Year'), ('3', 'Third Year'), ('4', 'Fourth Year')]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='voter')
    email = models.EmailField(unique=True)
    branch = models.CharField(max_length=50, choices=BRANCH_CHOICES, default='CSE')
    year_of_study = models.CharField(max_length=1, choices=YEAR_CHOICES, default='1')
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def save(self, *args, **kwargs):
        if self.is_superuser and self.role != 'admin':
            self.role = 'admin'
            if kwargs.get('update_fields') is not None:
                kwargs['update_fields'] = set(kwargs['update_fields']) | {'role'}
        super().save(*args, **kwargs)

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    def __str__(self):
        return f'{self.display_name} ({self.email})'

class VoterProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    # Retained for compatibility with the original database; decisions use Vote rows.
    has_voted = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    approved = models.BooleanField(default=False)

    def __str__(self):
        return self.user.display_name

class CandidateProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    manifesto = models.TextField(blank=True, help_text='Your campaign manifesto and promises')
    slogan = models.CharField(max_length=200, blank=True, help_text='Campaign slogan or motto')
    votes_received = models.IntegerField(default=0)  # legacy field; not used for results

    def __str__(self):
        return self.user.display_name

class Election(models.Model):
    name = models.CharField(max_length=255)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    candidates = models.ManyToManyField(CandidateProfile, blank=True, related_name='elections')

    def __str__(self):
        return self.name

    def clean(self):
        if self.start_date and self.end_date and self.start_date >= self.end_date:
            raise ValidationError('Start date must be before end date.')

    def is_voting_open(self):
        now = timezone.now()
        return self.is_active and self.start_date <= now < self.end_date

    def has_ended(self):
        return timezone.now() >= self.end_date

    @property
    def status(self):
        if self.has_ended():
            return 'Ended'
        if not self.is_active:
            return 'Paused'
        if self.start_date > timezone.now():
            return 'Scheduled'
        return 'Open'

class Vote(models.Model):
    voter = models.ForeignKey(VoterProfile, on_delete=models.PROTECT)
    candidate = models.ForeignKey(CandidateProfile, on_delete=models.PROTECT)
    election = models.ForeignKey(Election, on_delete=models.PROTECT)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('voter', 'election')

    def __str__(self):
        return f'Ballot #{self.pk} — {self.election}'
