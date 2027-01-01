from django.urls import path
from . import views
urlpatterns = [
    path('',views.login_view,name='index'),
    path('login/',views.login_view,name='login'),
    path('register/',views.register_view,name='register'),
    path('dashboard/',views.dashboard_view,name='dashboard'),
    path('vote/',views.vote_view,name='vote'),
    path('vote/<int:election_id>/',views.vote_view,name='vote_specific'),
    path('submit-vote/',views.submit_vote_view,name='submit_vote'),
    path('results/',views.election_results,name='election_results'),
    path('results/<int:election_id>/',views.election_results,name='election_results_specific'),
    path('candidate/dashboard/',views.candidate_dashboard_view,name='candidate_dashboard'),
    path('candidate/profile/',views.candidate_profile_view,name='candidate_profile'),
    path('admin-panel/',views.admin_panel_view,name='admin_panel'),
    path('students/<int:user_id>/approval/',views.approve_student,name='approve_student'),
    path('promote-candidate/',views.promote_candidate_view,name='promote_candidate'),
    path('manage-elections/',views.manage_elections_view,name='manage_elections'),
    path('create-election/',views.create_election_view,name='create_election'),
    path('toggle-election/<int:election_id>/',views.toggle_election_status_view,name='toggle_election'),
    path('delete-election/<int:election_id>/',views.delete_election_view,name='delete_election'),
    path('account/password/',views.change_password_view,name='change_password'),
    path('logout/',views.logout_view,name='logout'),
]
