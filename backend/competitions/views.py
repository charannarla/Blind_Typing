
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
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import (
    api_view,
    permission_classes
)
from rest_framework.permissions import AllowAny
from accounts.models import ParticipantProfile


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_competition(request):

    serializer = CompetitionRoomSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            room = serializer.save(
            conductor=(
            request.user
            if request.user.is_authenticated
             else None
            )
           )

            CompetitionParticipant.objects.create(
                room=room,
                user=request.user,
                participant_name=room.host_name,
                is_host=True
            )

        return Response({
            "message": "Competition room created successfully",
            "room": CompetitionRoomSerializer(room).data
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({
            "error": "Unable to create competition room.",
            "details": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def join_competition(request):

    room_code = request.data.get('room_code', '').strip().upper()
    password = request.data.get('password', '')

    print("JOIN API HIT")
    print("RECEIVED ROOM CODE:", repr(room_code))

    if not room_code:
        return Response(
            {"error": "Room code is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        room = CompetitionRoom.objects.get(room_code=room_code)
    except CompetitionRoom.DoesNotExist:
        return Response(
            {"error": "Competition room not found."},
            status=status.HTTP_404_NOT_FOUND
        )

    if room.status != 'waiting':
        return Response(
            {"error": "This competition has already started or completed."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if room.password:
        if not password or not check_password(password, room.password):
            return Response(
                {"error": "Incorrect room password."},
                status=status.HTTP_403_FORBIDDEN
            )

    # Identify authenticated participant or guest.
    if request.user.is_authenticated:

        user = request.user

        # A conductor cannot join as a participant.
        is_host = CompetitionParticipant.objects.filter(
            room=room,
            user=user,
            is_host=True,
            is_active=True
        ).exists()

        if is_host:
            return Response(
                {"error": "The conductor cannot join as a participant."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Prevent duplicate account registration.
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
        except (AttributeError, ParticipantProfile.DoesNotExist):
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

    # Prevent duplicate names.
    if CompetitionParticipant.objects.filter(
        room=room,
        participant_name__iexact=participant_name
    ).exists():
        return Response(
            {"error": "This participant name is already registered in this room."},
            status=status.HTTP_409_CONFLICT
        )

    try:
        with transaction.atomic():

            participant = CompetitionParticipant.objects.create(
                room=room,
                user=user,
                participant_name=participant_name,
                is_host=False
            )

        print("JOIN SUCCESS:", participant.id)

        return Response({
            "message": "Successfully joined competition!",
            "room": {
                "room_code": room.room_code,
                "room_name": room.room_name,
                "passage": room.passage,
                "duration": room.duration,
                "start_mode": room.start_mode,
                "status": room.status,
                "started_at": room.started_at,
            },
            "participant": {
                "id": participant.id,
                "participant_name": participant.participant_name,
                "is_host": participant.is_host,
                "room_code": room.room_code,
                "started_at": participant.started_at,
            }
        }, status=status.HTTP_201_CREATED)

    except IntegrityError:
        return Response(
            {"error": "Already registered in this room or participant name taken."},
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
        is_active=True,
        is_host=False
    ).select_related(
        'user',
        'user__participant_profile'
    ).order_by('joined_at')

    participant_data = []

    for participant in participants:

        profile = (
            getattr(
                participant.user,
                'participant_profile',
                None
            )
            if participant.user else None
        )

        participant_data.append({
            "id": participant.id,
            "participant_name": (
                profile.full_name
                if profile else participant.participant_name
            ),
            "registration_number": (
                profile.registration_number
                if profile else None
            ),
            "branch": profile.branch if profile else None,
            "section": profile.section if profile else None,
            "is_host": False,
            "is_active": participant.is_active,
            "joined_at": participant.joined_at,
            "participant_started_at": participant.started_at,
        })

    return Response({
        "room_code": room.room_code,
        "room_name": room.room_name,
        "passage": room.passage,
        "duration": room.duration,
        "start_mode": room.start_mode,
        "status": room.status,
        "started_at": room.started_at,
        "total_participants": len(participant_data),
        "participants": participant_data,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
def start_competition(request):
    room_code = request.data.get('room_code', '').strip().upper()

    if not room_code:
        return Response(
            {"error": "Room code is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    with transaction.atomic():
        room = get_object_or_404(
            CompetitionRoom.objects.select_for_update(),
            room_code=room_code
        )

        is_host = CompetitionParticipant.objects.filter(
            room=room,
            user=request.user,
            is_host=True,
            is_active=True
        ).exists()

        if not is_host:
            return Response(
                {"error": "Only the host can start this competition."},
                status=status.HTTP_403_FORBIDDEN
            )

        if room.start_mode != 'together':
            return Response(
                {"error": "This room uses Individual Start mode."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if room.status != 'waiting':
            return Response(
                {"error": "Competition cannot be started in its current state."},
                status=status.HTTP_400_BAD_REQUEST
            )

        room.started_at = timezone.now()
        room.status = 'in_progress'
        room.save(update_fields=['started_at', 'status'])

    return Response({
        "message": "Competition started successfully.",
        "room_code": room.room_code,
        "status": room.status,
        "started_at": room.started_at
    }, status=status.HTTP_200_OK)




@api_view(['POST'])
def start_individual_competition(request):
    room_code = request.data.get('room_code', '').strip().upper()

    if not room_code:
        return Response(
            {"error": "Room code is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    with transaction.atomic():
        room = get_object_or_404(
            CompetitionRoom.objects.select_for_update(),
            room_code=room_code
        )

        if room.start_mode != 'individual':
            return Response(
                {"error": "This room uses Together Start mode."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if room.status != 'waiting':
            return Response(
                {"error": "This competition is no longer accepting starts."},
                status=status.HTTP_400_BAD_REQUEST
            )

        participant = get_object_or_404(
            CompetitionParticipant.objects.select_for_update(),
            room=room,
            user=request.user,
            is_active=True
        )
        if participant.is_host:
          return Response(
           {"error": "Conductors cannot participate in typing."},
          status=status.HTTP_403_FORBIDDEN
      )
        if participant.started_at:
            return Response(
                {
                    "error": "You have already started.",
                    "started_at": participant.started_at
                },
                status=status.HTTP_409_CONFLICT
            )

        participant.started_at = timezone.now()
        participant.save(update_fields=['started_at'])

    return Response({
        "message": "Your individual competition has started.",
        "room_code": room.room_code,
        "participant_id": participant.id,
        "started_at": participant.started_at,
        "duration": room.duration
    }, status=status.HTTP_200_OK)



@api_view(['POST'])
def submit_competition_result(request):

    room_code = request.data.get('room_code', '').strip().upper()
    participant_id = request.data.get('participant_id')
      

    if not room_code or not participant_id:
        return Response(
            {"error": "Room code and participant ID are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    with transaction.atomic():
        # print("STATUS:", response.status_code)
        # print("RESPONSE:", response.data)

        room = get_object_or_404(
            CompetitionRoom.objects.select_for_update(),
            room_code=room_code
        )
         # Prevent submissions after finalization.
        if room.status == 'completed':
          return Response(
         {"error": "Competition has already been finalized."},
         status=status.HTTP_409_CONFLICT
        )
        participant = get_object_or_404(
            CompetitionParticipant.objects.select_for_update(),
            id=participant_id,
            room=room,
            is_active=True
        )
        if participant.is_host:
          return Response(
        {"error": "Conductors cannot submit typing results."},
        status=status.HTTP_403_FORBIDDEN
           )

        # Verify participant ownership.
        if not request.user.is_authenticated:
            return Response(
                {"error": "Authentication required."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if participant.user_id != request.user.id:
            return Response(
                {"error": "You cannot submit another participant's result."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Verify that the participant actually started.
        if room.start_mode == 'together':
            if not room.started_at:
                return Response(
                    {"error": "Competition has not started."},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            if not participant.started_at:
                return Response(
                    {"error": "You have not started your attempt."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Prevent duplicate submissions.
        if CompetitionResult.objects.filter(
            room=room,
            participant=participant
        ).exists():
            return Response(
                {"error": "Result already submitted."},
                status=status.HTTP_409_CONFLICT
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
                completion_time=data.get('completion_time', 0),
                manual_errors=data.get('manual_errors', 0),
                mistake_corrections=data.get('mistake_corrections', 0),
                is_completed=True,
                speed_decision='pending',
                speed_points=0,
                final_score=0,
            )

        except Exception as e:
         import traceback
         traceback.print_exc()

         return Response(
          {
            "error": "Unable to save result.",
            "details": str(e)
        },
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

@api_view(['POST'])
def set_speed_decision(request):

    room_code = request.data.get('room_code', '').strip().upper()
    result_id = request.data.get('result_id')
    decision = request.data.get('decision', '').strip().lower()

    if not room_code or not result_id:
        return Response(
            {"error": "Room code and result ID are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if decision not in ['approved', 'disqualified', 'pending']:
        return Response(
            {"error": "Invalid speed decision."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    room = get_object_or_404(CompetitionRoom, room_code=room_code)

    is_host = CompetitionParticipant.objects.filter(
        room=room,
        user=request.user,
        is_host=True,
        is_active=True
    ).exists()

    if not is_host:
        return Response(
            {"error": "Only the conductor can review speed results."},
            status=status.HTTP_403_FORBIDDEN
        )

    if room.status == 'completed':
        return Response(
            {"error": "This competition is already finalized."},
            status=status.HTTP_400_BAD_REQUEST
        )

    result = get_object_or_404(
        CompetitionResult,
        id=result_id,
        room=room
    )

    # A participant must complete the passage and achieve 90% accuracy.
    passage_completed = (
        result.total_chars > 0
        and result.correct_chars + result.incorrect_chars
        >= result.total_chars
    )

    eligible = (
        result.is_completed
        and passage_completed
        and result.accuracy >= 90
    )

    if decision == 'approved' and not eligible:
        return Response(
            {"error": "This participant is not eligible for speed points."},
            status=status.HTTP_400_BAD_REQUEST
        )

    result.speed_decision = decision
    result.save(update_fields=['speed_decision'])

    return Response({
        "message": "Speed decision saved successfully.",
        "result_id": result.id,
        "speed_decision": result.speed_decision,
        "eligible": eligible
    }, status=status.HTTP_200_OK)




@api_view(['POST'])
def finalize_competition(request):

    room_code = request.data.get('room_code', '').strip().upper()

    if not room_code:
        return Response(
            {"error": "Room code is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    with transaction.atomic():

        room = get_object_or_404(
            CompetitionRoom.objects.select_for_update(),
            room_code=room_code
        )

        is_host = CompetitionParticipant.objects.filter(
            room=room,
            user=request.user,
            is_host=True,
            is_active=True
        ).exists()

        if not is_host:
            return Response(
                {"error": "Only the conductor can finalize results."},
                status=status.HTTP_403_FORBIDDEN
            )

        if room.status == 'completed':
            return Response(
                {"error": "Results are already finalized."},
                status=status.HTTP_409_CONFLICT
            )

        if room.start_mode == 'together' and room.status != 'in_progress':
            return Response(
                {"error": "Competition has not started."},
                status=status.HTTP_400_BAD_REQUEST
            )

        participants = CompetitionParticipant.objects.filter(
          room=room,
          is_host=False,
          is_active=True
      )

        results = list(
          CompetitionResult.objects.select_for_update().filter(
        room=room,
        participant__is_host=False
       ).select_related(
        'participant',
        'participant__user'
    )
     )

        if not results:
            return Response(
                {"error": "No participant results are available."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Every active participant must submit before finalisation.
        submitted_ids = {r.participant_id for r in results}

        missing = participants.exclude(
            id__in=submitted_ids
        ).count()

        if missing:
            return Response(
                {
                    "error": "Some participants have not submitted yet.",
                    "missing_submissions": missing
                },
                status=status.HTTP_409_CONFLICT
            )

        approved_results = []

        for result in results:

            eligible = (
                result.is_completed
                and result.total_chars > 0
                and result.correct_chars + result.incorrect_chars
                    >= result.total_chars
                and result.accuracy >= 90
            )

            if result.speed_decision == 'approved' and eligible:
                speed_rate = (
                    result.correct_chars * 60 / result.completion_time
                    if result.completion_time > 0 else 0
                )

                approved_results.append((result, speed_rate))

        highest_speed = max(
            (rate for _, rate in approved_results),
            default=0
        )

        speed_rates = {
            result.id: rate
            for result, rate in approved_results
        }

        approved_ids = set(speed_rates.keys())

        for result in results:

            if result.id in approved_ids and highest_speed > 0:
                result.speed_points = round(
                    speed_rates[result.id] / highest_speed * 100,
                    2
                )
            else:
                result.speed_points = 0

            result.final_score = round(
                result.accuracy * 0.70
                + result.speed_points * 0.30,
                2
            )

        # Highest score first; faster completion breaks a tie.
        results.sort(
            key=lambda r: (
                -r.final_score,
                r.completion_time,
                r.submitted_at,
                r.id
            )
        )

        # Competition ranking: equal score AND time share a rank.
        previous_key = None
        previous_rank = None

        for index, result in enumerate(results):

            current_key = (
                result.final_score,
                result.completion_time
            )

            if current_key == previous_key:
                result.rank = previous_rank
            else:
                result.rank = index + 1
                previous_rank = result.rank

            previous_key = current_key

        CompetitionResult.objects.bulk_update(
            results,
            ['speed_points', 'final_score', 'rank']
        )

        room.status = 'completed'
        room.save(update_fields=['status'])

    return Response({
        "message": "Competition finalized successfully.",
        "room_code": room.room_code,
        "total_results": len(results),
        "approved_speed_results": len(approved_results),
        "leaderboard_url": (
            f"/api/competitions/{room.room_code}/leaderboard/"
        )
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_competition_leaderboard(request, room_code):

    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    room = get_object_or_404(
        CompetitionRoom,
        room_code=room_code.strip().upper()
    )

    membership = CompetitionParticipant.objects.filter(
        room=room,
        user=request.user,
        is_active=True
    ).first()

    if not membership:
        return Response(
            {"error": "You are not a member of this room."},
            status=status.HTTP_403_FORBIDDEN
        )

    if room.status != 'completed':
        return Response(
            {"error": "Results have not been finalized."},
            status=status.HTTP_409_CONFLICT
        )

    results = CompetitionResult.objects.filter(
    room=room,
    participant__is_host=False
     ).select_related(
    'participant',
    'participant__user'
     )

    if not membership.is_host:
      results = results.filter(
        participant=membership
    )

    results = results.order_by('rank', 'completion_time')

    leaderboard = []

    for result in results:

        player = result.participant

        profile = (
            getattr(player.user, 'participant_profile', None)
            if player.user else None
        )

        eligible = (
            result.is_completed
            and result.total_chars > 0
            and result.correct_chars + result.incorrect_chars
                >= result.total_chars
            and result.accuracy >= 90
        )

        leaderboard.append({
    'participant_id': player.id,
    'rank': result.rank,

    'participant_name': (
        profile.full_name if profile
        else player.participant_name
    ),
    'registration_number': (
        profile.registration_number if profile else None
    ),
    'branch': profile.branch if profile else None,
    'section': profile.section if profile else None,

    'accuracy': result.accuracy,
    'gross_wpm': result.gross_wpm,
    'net_wpm': result.net_wpm,

    'correct_chars': result.correct_chars,
    'incorrect_chars': result.incorrect_chars,
    'total_chars': result.total_chars,

    'manual_errors': result.manual_errors,
    'mistake_corrections': result.mistake_corrections,

    'completion_time': result.completion_time,

    'speed_decision': result.speed_decision,
    'speed_points': result.speed_points,
    'speed_eligible': (
        result.is_completed
        and result.total_chars > 0
        and result.correct_chars + result.incorrect_chars
            >= result.total_chars
        and result.accuracy >= 90
    ),

    'final_score': result.final_score,
})

    return Response({
        "room_code": room.room_code,
        "room_name": room.room_name,
        "is_conductor": membership.is_host,
        "total_results": len(leaderboard),
        "leaderboard": leaderboard,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
def update_result_review(request):

    room_code = request.data.get('room_code', '').strip().upper()
    result_id = request.data.get('result_id')

    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    room = get_object_or_404(
        CompetitionRoom,
        room_code=room_code
    )

    is_host = CompetitionParticipant.objects.filter(
        room=room,
        user=request.user,
        is_host=True,
        is_active=True
    ).exists()

    if not is_host:
        return Response(
            {"error": "Only the conductor can review results."},
            status=status.HTTP_403_FORBIDDEN
        )

    if room.status == 'completed':
        return Response(
            {"error": "Competition already finalized."},
            status=status.HTTP_409_CONFLICT
        )

    result = get_object_or_404(
        CompetitionResult,
        id=result_id,
        room=room
    )

    try:
        manual_errors = int(request.data['manual_errors'])
        mistake_corrections = int(
            request.data['mistake_corrections']
        )

        if manual_errors < 0 or mistake_corrections < 0:
            raise ValueError()

    except (KeyError, TypeError, ValueError):
        return Response(
            {"error": "Invalid review values."},
            status=status.HTTP_400_BAD_REQUEST
        )

    result.manual_errors = manual_errors
    result.mistake_corrections = mistake_corrections

    result.save(update_fields=[
        'manual_errors',
        'mistake_corrections'
    ])

    return Response({
        "message": "Participant review saved.",
        "result_id": result.id,
        "manual_errors": result.manual_errors,
        "mistake_corrections": result.mistake_corrections
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_conductor_competition_history(request):

    rooms = CompetitionRoom.objects.filter(
        conductor=request.user
    ).prefetch_related(
        'participants__user__participant_profile',
        'results'
    ).order_by('-created_at')

    history = []

    for room in rooms:

        participants = []

        room_participants = room.participants.filter(
            is_host=False
        ).order_by('joined_at')

        for participant in room_participants:

            result = participant.results.first()

            profile = (
                getattr(
                    participant.user,
                    'participant_profile',
                    None
                )
                if participant.user else None
            )

            participants.append({
                'participant_id': participant.id,
                'participant_name': (
                    profile.full_name
                    if profile else participant.participant_name
                ),
                'registration_number': (
                    profile.registration_number
                    if profile else None
                ),
                'branch': profile.branch if profile else None,
                'section': profile.section if profile else None,

                'joined_at': participant.joined_at,

                'submitted': result is not None,

                'rank': result.rank if result else None,
                'accuracy': result.accuracy if result else None,
                'gross_wpm': result.gross_wpm if result else None,
                'net_wpm': result.net_wpm if result else None,

                'correct_chars': (
                    result.correct_chars if result else None
                ),
                'incorrect_chars': (
                    result.incorrect_chars if result else None
                ),
                'total_chars': (
                    result.total_chars if result else None
                ),
                'manual_errors': (
                    result.manual_errors if result else None
                ),
                'mistake_corrections': (
                    result.mistake_corrections if result else None
                ),
                'completion_time': (
                    result.completion_time if result else None
                ),
                'speed_decision': (
                    result.speed_decision if result else None
                ),
                'speed_points': (
                    result.speed_points if result else None
                ),
                'final_score': (
                    result.final_score if result else None
                ),
            })

        # Sort participants by final rank.
        participants.sort(
            key=lambda p: (
                p['rank'] is None,
                p['rank'] if p['rank'] is not None else 999999
            )
        )

        history.append({
            'room_code': room.room_code,
            'room_name': room.room_name,
            'host_name': room.host_name,
            'created_at': room.created_at,
            'started_at': room.started_at,
            'duration': room.duration,
            'start_mode': room.start_mode,
            'status': room.status,

            'total_participants': len(participants),

            'total_submissions': sum(
                1 for p in participants if p['submitted']
            ),

            'participants': participants,
        })

    return Response({
        'conductor': request.user.username,

        'total_created': rooms.count(),

        'total_completed': rooms.filter(
            status='completed'
        ).count(),

        'total_in_progress': rooms.filter(
            status='in_progress'
        ).count(),

        'total_waiting': rooms.filter(
            status='waiting'
        ).count(),

        'competitions': history,

    }, status=status.HTTP_200_OK)
