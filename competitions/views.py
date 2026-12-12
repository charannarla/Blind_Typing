
from django.db import transaction

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import CompetitionParticipant
from .serializers import CompetitionRoomSerializer
from django.contrib.auth.hashers import check_password
from django.db import IntegrityError
from .models import CompetitionRoom, CompetitionParticipant


@api_view(['POST'])
def create_competition(request):

    serializer = CompetitionRoomSerializer(
        data=request.data
    )

    if serializer.is_valid():

        try:
            with transaction.atomic():

                room = serializer.save()

                # Automatically register the room creator as host
                CompetitionParticipant.objects.create(
                 room=room,
                 user=request.user if request.user.is_authenticated else None,
                  participant_name=room.host_name,
                  is_host=True
                   )

            return Response(
                {
                    "message": "Competition room created successfully",
                    "room": CompetitionRoomSerializer(room).data
                },
                status=status.HTTP_201_CREATED
            )

        except Exception:
            return Response(
                {
                    "message": "Unable to create competition room."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )




@api_view(['POST'])
def join_competition(request):

    room_code = request.data.get('room_code', '').strip().upper()
    password = request.data.get('password', '')

    # Validate room code
    if not room_code:
        return Response(
            {"error": "Room code is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Find room
    try:
        room = CompetitionRoom.objects.get(room_code=room_code)
    except CompetitionRoom.DoesNotExist:
        return Response(
            {"error": "Competition room not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    # Check room status
    if room.status != 'waiting':
        return Response(
            {"error": "This competition has already started or completed."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Verify room password
    if room.password:
        if not password or not check_password(password, room.password):
            return Response(
                {"error": "Incorrect room password."},
                status=status.HTTP_403_FORBIDDEN
            )

    # Determine participant identity
    if request.user.is_authenticated:

        user = request.user

        # Prevent the same account joining twice
        if CompetitionParticipant.objects.filter(
            room=room,
            user=user
        ).exists():
            return Response(
                {"error": "You have already joined this competition."},
                status=status.HTTP_409_CONFLICT
            )

        try:
            participant_name = user.participant_profile.full_name.strip()
        except AttributeError:
            return Response(
                {"error": "Participant profile not found."},
                status=status.HTTP_400_BAD_REQUEST
            )

    else:
        user = None
        participant_name = request.data.get(
            'participant_name', ''
        ).strip()

        if not participant_name:
            return Response(
                {"error": "Participant name is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

    # Prevent duplicate participant names
    if CompetitionParticipant.objects.filter(
        room=room,
        participant_name__iexact=participant_name
    ).exists():
        return Response(
            {"error": "This participant name is already registered in this room."},
            status=status.HTTP_409_CONFLICT
        )

    # Register participant
    try:
        with transaction.atomic():

            participant = CompetitionParticipant.objects.create(
                room=room,
                user=user,
                participant_name=participant_name,
                is_host=False
            )

        return Response(
            {
                "message": "Successfully joined competition!",
                "participant": {
                    "id": participant.id,
                    "participant_name": participant.participant_name,
                    "is_host": participant.is_host,
                    "room_code": room.room_code
                }
            },
            status=status.HTTP_201_CREATED
        )

    except IntegrityError:
        return Response(
            {"error": "You are already registered in this room or the participant name is taken."},
            status=status.HTTP_409_CONFLICT
        )


@api_view(['GET'])
def get_room_participants(request, room_code):

    room_code = room_code.strip().upper()

    try:
        room = CompetitionRoom.objects.get(
            room_code=room_code
        )
    except CompetitionRoom.DoesNotExist:
        return Response(
            {"error": "Competition room not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    participants = room.participants.filter(
        is_active=True
    ).order_by('joined_at')

    participant_data = [
        {
            "id": participant.id,
            "participant_name": participant.participant_name,
            "is_host": participant.is_host,
            "is_active": participant.is_active,
            "joined_at": participant.joined_at
        }
        for participant in participants
    ]

    return Response(
        {
            "room_code": room.room_code,
            "room_name": room.room_name,
            "status": room.status,
            "total_participants": len(participant_data),
            "participants": participant_data
        },
        status=status.HTTP_200_OK
    )
     