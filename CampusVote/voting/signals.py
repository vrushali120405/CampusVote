from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser, VoterProfile, CandidateProfile

@receiver(post_save, sender=CustomUser)
def ensure_profile(sender, instance, **kwargs):
    if not instance.is_superuser and instance.role == 'voter':
        VoterProfile.objects.get_or_create(user=instance)
    elif not instance.is_superuser and instance.role == 'candidate':
        CandidateProfile.objects.get_or_create(user=instance)
