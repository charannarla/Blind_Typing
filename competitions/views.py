
from django.db import transaction

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import CompetitionParticipant
from .serializers import CompetitionRoomSerializer
from django.contrib.auth.hashers import check_password
from django.db import IntegrityError
from .models import CompetitionRoom, CompetitionParticipant
from django.shortcuts import get_object_or_404
from .models import CompetitionResult, CompetitionRoom, CompetitionParticipant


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





@api_view(['POST'])
def submit_competition_result(request):

    room_code = request.data.get('room_code', '').strip().upper()
    participant_id = request.data.get('participant_id')

    if not room_code or not participant_id:
        return Response(
            {"error": "Room code and participant ID are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    room = get_object_or_404(
        CompetitionRoom,
        room_code=room_code
    )

    if room.status != 'in_progress':
        return Response(
            {"error": "Competition is not in progress."},
            status=status.HTTP_400_BAD_REQUEST
        )

    participant = get_object_or_404(
        CompetitionParticipant,
        id=participant_id,
        room=room,
        is_active=True
    )

    if request.user.is_authenticated:
        if participant.user_id != request.user.id:
            return Response(
                {"error": "You cannot submit another participant's result."},
                status=status.HTTP_403_FORBIDDEN
            )

    data = request.data

    try:
        result = CompetitionResult.objects.create(
            room=room,
            participant=participant,
            gross_wpm=data.get('gross_wpm', 0),
            net_wpm=data.get('net_wpm', 0),
            accuracy=data.get('accuracy', 0),
            correct_chars=data.get('correct_chars', 0),
            incorrect_chars=data.get('incorrect_chars', 0),
            total_chars=data.get('total_chars', 0),
            completion_time=data.get('completion_time', 0)
        )

    except Exception:
        return Response(
            {"error": "Unable to save result."},
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        {
            "message": "Result submitted successfully.",
            "result": {
                "id": result.id,
                "participant": participant.participant_name,
                "net_wpm": result.net_wpm,
                "accuracy": result.accuracy
            }
        },
        status=status.HTTP_201_CREATED
    )
     