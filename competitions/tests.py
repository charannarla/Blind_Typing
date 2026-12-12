
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth.hashers import check_password

from .models import CompetitionRoom, CompetitionParticipant
from accounts.models import ParticipantProfile
from django.contrib.auth.models import User


class CompetitionAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.room_data = {
            'room_name': 'Test Competition',
            'host_name': 'Charan',
            'password': 'RoomPassword123!',
            'passage': 'This is a typing competition test passage.',
            'duration': 60,
            'start_mode': 'together',
        }

    def create_room(self):
        return self.client.post(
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

        join_response = self.client.post(
            '/api/competitions/join/',
            {
                'room_code': room_code,
                'participant_name': 'Participant1',
                'password': 'RoomPassword123!',
            },
            format='json'
        )
        print("JOIN RESPONSE:", join_response.data)
        self.assertEqual(join_response.status_code, 201)

    def test_incorrect_room_password_rejected(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        join_response = self.client.post(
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

        self.client.post(
            '/api/competitions/join/',
            payload,
            format='json'
        )

        second_response = self.client.post(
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

        join_response = self.client.post(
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

        self.client.post(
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
            2
        )

    def test_nonexistent_room_returns_404(self):
        response = self.client.get(
            '/api/competitions/INVALID1/participants/'
        )

        self.assertEqual(response.status_code, 404)


    
    def test_create_competition_missing_required_fields(self):
        response = self.client.post(
            '/api/competitions/create/',
            {},
            format='json'
        )

        self.assertEqual(response.status_code, 400)

    def test_join_without_password_rejected(self):
        response = self.create_room()
        room_code = response.data['room']['room_code']

        join_response = self.client.post(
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

        join_response = self.client.post(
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
        response = self.client.post(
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

        response = self.client.post(
            '/api/competitions/create/',
            room_data,
            format='json'
        )

        room_code = response.data['room']['room_code']

        join_response = self.client.post(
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

        join_response = self.client.post(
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

      join_response = self.client.post(
        '/api/competitions/join/',
        {
            'room_code': room_code,
            'password': 'RoomPassword123!',
        },
        format='json'
    )

      self.assertEqual(join_response.status_code, 201)

      participant = CompetitionParticipant.objects.get(
        room__room_code=room_code,
        user=user
      )

      self.assertEqual(participant.user, user)
      self.assertEqual(participant.participant_name, 'Player123')