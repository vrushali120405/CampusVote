from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Election, CandidateProfile

class StudentRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'username', 'email', 'branch', 'year_of_study', 'password1', 'password2')
        labels = {'username': 'Student ID / username', 'first_name': 'First name', 'last_name': 'Last name'}

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True

class ElectionForm(forms.ModelForm):
    candidates = forms.ModelMultipleChoiceField(
        queryset=CandidateProfile.objects.none(), widget=forms.CheckboxSelectMultiple,
        required=True, help_text='Select the candidates who will appear on this election ballot.')
    class Meta:
        model = Election
        fields = ['name', 'start_date', 'end_date', 'is_active', 'candidates']
        labels = {'is_active': 'Enable voting within scheduled dates'}
        widgets = {'start_date': forms.DateTimeInput(attrs={'type':'datetime-local'}, format='%Y-%m-%dT%H:%M'),
                   'end_date': forms.DateTimeInput(attrs={'type':'datetime-local'}, format='%Y-%m-%dT%H:%M')}

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['candidates'].queryset = CandidateProfile.objects.filter(user__role='candidate', user__is_active=True).select_related('user').order_by('user__first_name')

class CandidateForm(forms.ModelForm):
    class Meta:
        model = CandidateProfile
        fields = ['slogan', 'manifesto']
        widgets = {'manifesto': forms.Textarea(attrs={'rows': 6})}
