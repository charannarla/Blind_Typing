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
    '<str:room_code>/participants/',
    views.get_room_participants,
    name='get_room_participants'
),
]