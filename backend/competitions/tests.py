
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth.hashers import check_password

from .models import (
    CompetitionRoom,
    CompetitionParticipant,
    CompetitionResult
)
from accounts.models import ParticipantProfile
from django.contrib.auth.models import User
from django.utils import timezone


class CompetitionAPITests(TestCase):

    
    def setUp(self):
       self.client = APIClient()
       self.guest_client = APIClient()

       self.host = User.objects.create_user(
        username='test_host',
        password='TestPassword123!'
       )

       # Authenticated conductor
       self.client.force_authenticate(user=self.host)

       self.room_data = {
        'room_name': 'Test Competition',
        'host_name': 'Charan',
        'password': 'RoomPassword123!',
        'passage': 'This is a typing competition test passage.',
        'duration': 60,
        'start_mode': 'together',
      }

    def create_room(self):
        return self.guest_client(
            '/api/competitions/create/',
            self.room_data,
            format='json'
        )

    def test_create_competition_success(self):
        response = self.create_room()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(CompetitionRoom.objects.count(), 1)

    def test_host_is_registered_automatically(self):
        response = self.create_room()

        room_code = response.data['room']['room_code']

        participant = CompetitionParticipant.objects.get(
            room__room_code=room_code,
            participant_name='Charan'
        )

        self.assertTrue(participant.is_host)

    def test_room_password_is_hashed(self):
        self.create_room()

        room = CompetitionRoom.objects.first()

        self.assertNotEqual(
            room.password,
            'RoomPassword123!'
        )

        self.assertTrue(
            check_password(
                'RoomPassword123!',
                room.password
            )
        )

    def test_join_competition_success(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        join_response = self.guest_client.post(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Participant1',
                'password': 'RoomPassword123!',
            },
            format='json'
        )
        print("JOIN STATUS:", join_response.status_code)
        print("JOIN RESPONSE:", join_response.data)

        self.assertEqual(join_response.status_code, 201)

    def test_incorrect_room_password_rejected(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        join_response = self.guest_client(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Participant1',
                'password': 'WrongPassword',
            },
            format='json'
        )

        self.assertEqual(join_response.status_code, 403)

    def test_duplicate_participant_rejected(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        payload = {
            'room_code': room_code,
            'participant_name': 'Participant1',
            'password': 'RoomPassword123!',
        }

        self.guest_client.post(
            '/api/competitions/join/',
            payload,
            format='json'
        )

        second_response = self.guest_client(
            '/api/competitions/join/',
            payload,
            format='json'
        )

        self.assertEqual(second_response.status_code, 409)

    def test_started_room_rejects_joining(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        room = CompetitionRoom.objects.get(
            room_code=room_code
        )

        room.status = 'in_progress'
        room.save()

        join_response =self.guest_client(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Participant1',
                'password': 'RoomPassword123!',
            },
            format='json'
        )
       
        self.assertEqual(join_response.status_code, 400)

    def test_get_room_participants(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        self.guest_client.post(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Participant1',
                'password': 'RoomPassword123!',
            },
            format='json'
        )

        participants_response = self.client.get(
            f'/api/competitions/{room_code}/participants/'
        )

        self.assertEqual(
            participants_response.status_code,
            200
        )

        self.assertEqual(
            participants_response.data['total_participants'],
            1
        )

    def test_nonexistent_room_returns_404(self):
        response = self.client.get(
            '/api/competitions/INVALID1/participants/'
        )

        self.assertEqual(response.status_code, 404)


    
    def test_create_competition_missing_required_fields(self):
        response =self.guest_client(
            '/api/competitions/create/',
            {},
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_join_without_password_rejected(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        join_response = self.guest_client(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Participant2',
            },
            format='json'
        )

        self.assertEqual(join_response.status_code, 403)

    def test_join_with_empty_participant_name(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        join_response = self.guest_client.post(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': '   ',
                'password': 'RoomPassword123!',
            },
            format='json'
        )

        self.assertEqual(join_response.status_code, 400)

    def test_join_with_missing_room_code(self):
        response = self.guest_client(
            '/api/competitions/join/',
            {
                'participant_name': 'Participant2',
                'password': 'RoomPassword123!',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_inactive_participants_are_not_returned(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        participant = CompetitionParticipant.objects.create(
            room=CompetitionRoom.objects.get(room_code=room_code),
            participant_name='InactiveUser',
            is_active=False
        )

        participants_response = self.client.get(
            f'/api/competitions/{room_code}/participants/'
        )

        returned_ids = [
            item['id']
            for item in participants_response.data['participants']
        ]

        self.assertNotIn(participant.id, returned_ids)

    def test_unprotected_room_can_be_joined_without_password(self):
        room_data = self.room_data.copy()
        room_data['password'] = ''

        response = self.guest_client.post(
            '/api/competitions/create/',
            room_data,
            format='json'
        )

        room_code = response.data['room']['room_code']

        join_response =self.guest_client.post(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Participant3',
            },
            format='json'
        )
        print("JOIN RESPONSE:", join_response.data)
        self.assertEqual(join_response.status_code, 201)


    def test_authenticated_host_is_linked_to_user(self):
           user = User.objects.create_user(
            username='host123',
            password='TestPassword123!'
        )

           self.client.force_authenticate(user=user)
           response = self.create_room()
            
           self.assertEqual(response.status_code, 201)
           

           participant = CompetitionParticipant.objects.get(
            room__room_code=response.data['room']['room_code'],
            is_host=True
        )

           self.assertEqual(participant.user, user)

    def test_authenticated_participant_is_linked_to_user(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        user = User.objects.create_user(
            username='player123',
            password='TestPassword123!'
        )
        ParticipantProfile.objects.create(
        user=user,
        full_name='Player123',
        registration_number='REG12345',
        college_name='Test College',
        phone='9876543210',
        email='player123@test.com',
        branch='CSE',
        section='A'
       )

        self.client.force_authenticate(user=user)

        join_response = self.guest_client(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Player123',
                'password': 'RoomPassword123!',
            },
            format='json'
        )
        print("JOIN RESPONSE:", join_response.data)
        self.assertEqual(join_response.status_code, 201)

        participant = CompetitionParticipant.objects.get(
            room__room_code=room_code,
            participant_name='Player123'
        )

        self.assertEqual(participant.user, user)
        
    
    def test_submit_competition_result_success(self):
        host = User.objects.create_user(
            username='host_result',
            password='TestPassword123!'
        )
        self.client.force_authenticate(user=host)

        response = self.create_room()
        room_code = response.data['room']['room_code']

        room = CompetitionRoom.objects.get(room_code=room_code)
        room.status = 'in_progress'
        room.started_at = timezone.now()
        room.save(update_fields=['status', 'started_at'])
        player = User.objects.create_user(
    username='player_result',
    password='TestPassword123!'
)

        participant = CompetitionParticipant.objects.create(
        room=room,
        user=player,
        participant_name='Player Result',
        is_host=False
          )

        self.client.force_authenticate(user=player)

        result_data = {
            'room_code': room_code,
            'participant_id': participant.id,
            'gross_wpm': 75,
            'net_wpm': 70,
            'accuracy': 98.5,
            'correct_chars': 350,
            'incorrect_chars': 8,
            'total_chars': 358,
            'manual_errors': 2,
            'mistake_corrections': 3,
            'completion_time': 60
        }

        response = self.guest_client(
            '/api/competitions/submit-result/',
            result_data,
            format='json'
        )
        print("ACTUAL STATUS:", response.status_code)
        print("ACTUAL RESPONSE:", response.data)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(CompetitionResult.objects.count(), 1)

    def test_duplicate_competition_result_rejected(self):
        host = User.objects.create_user(
            username='host_duplicate',
            password='TestPassword123!'
        )
        self.client.force_authenticate(user=host)

        response = self.create_room()
        room_code = response.data['room']['room_code']

        room = CompetitionRoom.objects.get(room_code=room_code)
        room.status = 'in_progress'
        room.started_at = timezone.now()
        room.save(update_fields=['status', 'started_at'])

        player = User.objects.create_user(
        username='duplicate_player',
        password='TestPassword123!'
         )

        participant = CompetitionParticipant.objects.create(
        room=room,
        user=player,
         participant_name='Duplicate Player',
        is_host=False
         )

        self.player_client.force_authenticate(user=player)

        result_data = {
            'room_code': room_code,
            'participant_id': participant.id,
            'gross_wpm': 75,
            'net_wpm': 70,
            'accuracy': 98.5,
            'correct_chars': 350,
            'incorrect_chars': 8,
            'total_chars': 358,
            'manual_errors': 2,
            'mistake_corrections': 3,
            'completion_time': 60
        }

        first = self.player_client.post(
        '/api/competitions/submit-result/',
         result_data,
         format='json'
        )

        second = self.player_client.post(
         '/api/competitions/submit-result/',
          result_data,
            format='json'
            )

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 409)
        self.assertEqual(CompetitionResult.objects.count(), 1)

    def test_finalize_competition_assigns_ranks(self):
        host = User.objects.create_user(
            username='host_finalize',
            password='TestPassword123!'
        )
        self.client.force_authenticate(user=host)

        response = self.create_room()
        room_code = response.data['room']['room_code']

        room = CompetitionRoom.objects.get(room_code=room_code)
        room.status = 'in_progress'
        room.save(update_fields=['status'])

        participant1 = CompetitionParticipant.objects.create(
        room=room,
        participant_name='Participant One',
        is_host=False
          )

        participant2 = CompetitionParticipant.objects.create(
            room=room,
            participant_name='Participant Two'
        )

        CompetitionResult.objects.create(
            room=room,
            participant=participant1,
            gross_wpm=80,
            net_wpm=75,
            accuracy=98,
            correct_chars=400,
            incorrect_chars=5,
            total_chars=405,
            manual_errors=1,
            mistake_corrections=1,
            completion_time=60
        )

        CompetitionResult.objects.create(
            room=room,
            participant=participant2,
            gross_wpm=70,
            net_wpm=65,
            accuracy=99,
            correct_chars=350,
            incorrect_chars=5,
            total_chars=355,
            manual_errors=2,
            mistake_corrections=2,
            completion_time=60
        )

        response = self.guest_client(
            '/api/competitions/finalize/',
            {'room_code': room_code},
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        room.refresh_from_db()
        self.assertEqual(room.status, 'completed')

        first_result = CompetitionResult.objects.get(
            participant=participant1,
        )
        second_result = CompetitionResult.objects.get(
            participant=participant2
        )

        self.assertEqual(first_result.rank, 2)
        self.assertEqual(second_result.rank, 1)

    def test_leaderboard_unavailable_before_completion(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        response = self.client.get(
            f'/api/competitions/{room_code}/leaderboard/'
        )

        self.assertEqual(response.status_code, 409)
