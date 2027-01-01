from django.db import migrations

def forwards(apps, schema_editor):
    Election = apps.get_model('voting','Election')
    Candidate = apps.get_model('voting','CandidateProfile')
    Voter = apps.get_model('voting','VoterProfile')
    Vote = apps.get_model('voting','Vote')
    # Old ballots offered every candidate globally. Preserve those choices and any historical votes.
    candidates = list(Candidate.objects.values_list('pk',flat=True))
    for election in Election.objects.all():
        election.candidates.set(candidates)
    Voter.objects.filter(email_verified=True).update(approved=True)
    Voter.objects.filter(pk__in=Vote.objects.values('voter_id')).update(approved=True)

class Migration(migrations.Migration):
    dependencies = [('voting','0007_election_candidates_voterprofile_approved_and_more')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
