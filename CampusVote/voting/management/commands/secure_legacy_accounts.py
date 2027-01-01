from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.contrib.sessions.models import Session
from voting.models import CustomUser

class Command(BaseCommand):
    help = 'Invalidate every existing password and session before creating a new owner account. Intended ONLY for legacy imports.'
    def add_arguments(self, parser):
        parser.add_argument('--confirm', action='store_true', help='Confirm that all existing users must receive new passwords.')
    @transaction.atomic
    def handle(self,*args,**options):
        if not options['confirm']:
            raise CommandError('This locks all existing accounts until their passwords are reset. Rerun with --confirm only if you intend this.')
        count=0
        for user in CustomUser.objects.all():
            user.set_unusable_password()
            user.save(update_fields=['password'])
            count+=1
        Session.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'{count} legacy passwords invalidated. Create a new superuser and reset individual accounts.'))
