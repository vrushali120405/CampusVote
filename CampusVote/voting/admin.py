from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser, VoterProfile, CandidateProfile, Election, Vote

class AdminUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('email','username','role','branch','year_of_study')

class AdminUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = '__all__'

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    add_form = AdminUserCreationForm
    form = AdminUserChangeForm
    list_display = ('email','username','role','branch','year_of_study','is_active','is_staff')
    list_filter = ('role','branch','year_of_study','is_active','is_staff')
    search_fields = ('username','email','first_name','last_name')
    ordering = ('email',)
    def has_delete_permission(self, request, obj=None):
        return False  # Disable accounts rather than removing election history.
    fieldsets = UserAdmin.fieldsets + (('Campus details',{'fields':('role','branch','year_of_study')}),)
    add_fieldsets = ((None,{'classes':('wide',),'fields':('email','username','first_name','last_name','role','branch','year_of_study','password1','password2','is_staff','is_active')}),)

@admin.register(VoterProfile)
class VoterProfileAdmin(admin.ModelAdmin):
    list_display = ('user','approved')
    list_filter = ('approved',)
    search_fields = ('user__username','user__email')
    fields = ('user','approved')
    readonly_fields = ('user',)
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False

@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ('user','slogan')
    fields = ('user','slogan','manifesto')
    readonly_fields = ('user',)
    search_fields = ('user__email','user__username')
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False

@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ('name','start_date','end_date','status')
    filter_horizontal = ('candidates',)
    readonly_fields = ('name','start_date','end_date','is_active','candidates')
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False

@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('id','election','timestamp')
    list_filter = ('election',)
    fields = ('id','election','timestamp')
    readonly_fields = fields
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False

admin.site.site_header = 'CampusVote • System administration'
admin.site.site_title = 'CampusVote Admin'
