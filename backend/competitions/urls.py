
from django.urls import path
from . import views

urlpatterns = [
    path(
        'create/',
        views.create_competition,
        name='create_competition'
    ),
    path(
        'join/',
        views.join_competition,
        name='join_competition'
    ),
    path(
        'start/',
        views.start_competition,
        name='start_competition'
    ),
    path(
        'submit-result/',
        views.submit_competition_result,
        name='submit_competition_result'
    ),
    path(
        'finalize/',
        views.finalize_competition,
        name='finalize_competition'
    ),
    path(
        '<str:room_code>/participants/',
        views.get_room_participants,
        name='get_room_participants'
    ),
    path(
        '<str:room_code>/leaderboard/',
        views.get_competition_leaderboard,
        name='competition_leaderboard'
    ),
    path(
    'start-individual/',
    views.start_individual_competition,
    name='start_individual_competition'
),
path('speed-decision/', views.set_speed_decision, name='set_speed_decision'),
path(
    'review-result/',
    views.update_result_review,
    name='update_result_review'
),
path(
    'conductor-history/',
    views.get_conductor_competition_history,
    name='conductor_competition_history'
),

]
