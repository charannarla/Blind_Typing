
from django.urls import path
from . import views

urlpatterns = [
    path(
        'register/',
        views.register_participant,
        name='register_participant'
    ),

    path(
        'login/',
        views.login_participant,
        name='login_participant'
    ),
    path(
    'profile/',
    views.participant_profile,
    name='participant_profile'
),
path('otp/request/', views.request_otp, name='request_otp'),
path('otp/verify/', views.verify_otp_api, name='verify_otp'),
path(
    'recovery/request/',
    views.recovery_request,
    name='recovery_request'
),

path(
    'recovery/verify/',
    views.recovery_verify,
    name='recovery_verify'
),

path(
    'recovery/complete/',
    views.recovery_complete,
    name='recovery_complete'
),
path(
    'change-participant-id/',
    views.change_participant_id,
    name='change_participant_id'
),

path(
    'change-password/',
    views.change_password,
    name='change_password'
),
]
