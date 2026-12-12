
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from .serializers import RegisterSerializer
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from .serializers import ParticipantProfileSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from django.core.exceptions import ImproperlyConfigured

from .models import OTPChallenge
from .otp_serializers import OTPRequestSerializer, OTPVerifySerializer
from .otp_services import send_otp, verify_otp

import secrets

from datetime import timedelta

from django.db import transaction
from django.contrib.auth.hashers import make_password

from django.utils import timezone

from .models import AccountRecoverySession, ParticipantProfile

from .otp_serializers import (
    AccountRecoveryRequestSerializer,
    AccountRecoveryVerifySerializer,
    AccountRecoveryCompleteSerializer,
)
from .serializers import (
    ChangeParticipantIDSerializer,
    ChangePasswordSerializer,
)
import uuid
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@permission_classes([AllowAny])
def register_participant(request):

    serializer = RegisterSerializer(data=request.data)

    if serializer.is_valid():
        participant = serializer.save()

        return Response({
            "message": "Registration successful!",
            "participant": {
                "participant_id": participant.user.username,
                "full_name": participant.full_name,
                "registration_number": participant.registration_number,
                "email": participant.email,
                "branch": participant.branch,
                "section": participant.section
            }
        }, status=status.HTTP_201_CREATED)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )



@api_view(['POST'])
@permission_classes([AllowAny])
def login_participant(request):

    participant_id = request.data.get('participant_id')
    password = request.data.get('password')

    if not participant_id or not password:
        return Response(
            {"error": "Participant ID and password are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(
        username=participant_id,
        password=password
    )

    if user is None:
        return Response(
            {"error": "Invalid Participant ID or password."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    token, created = Token.objects.get_or_create(user=user)

    profile = user.participant_profile

    return Response({
        "message": "Login successful!",
        "token": token.key,
        "participant": {
            "participant_id": user.username,
            "full_name": profile.full_name,
            "registration_number": profile.registration_number,
            "college_name": profile.college_name,
            "phone_masked": (
                f"******{profile.phone[-4:]}"
                if len(profile.phone) >= 4
                else "******"
            ),
            "email": profile.email,
            "branch": profile.branch,
            "section": profile.section
        }
    }, status=status.HTTP_200_OK)



@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def participant_profile(request):

    profile = request.user.participant_profile

    if request.method == 'GET':
        serializer = ParticipantProfileSerializer(profile)

        return Response({
            "message": "Profile retrieved successfully",
            "participant": serializer.data
        })

    serializer = ParticipantProfileSerializer(
        profile,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()

        return Response({
            "message": "Profile updated successfully",
            "participant": serializer.data
        })

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_otp(request):
    serializer = OTPRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    channel = serializer.validated_data['channel']
    purpose = serializer.validated_data['purpose']

    profile = request.user.participant_profile

    destinations = {
        'email': profile.email,
        'sms': profile.phone,
    }

    channels = ['email', 'sms'] if channel == 'both' else [channel]

    results = []
    errors = []

    for selected_channel in channels:
        try:
            challenge = send_otp(
                user=request.user,
                channel=selected_channel,
                purpose=purpose,
                destination=destinations[selected_channel],
            )

            results.append({
                'channel': selected_channel,
                'challenge_id': str(challenge.id),
                'message': 'Code sent successfully.',
            })

        except Exception as exc:
            errors.append({
                'channel': selected_channel,
                'message': str(exc),
            })

    return Response({
        'message': 'OTP request processed.',
        'sent': results,
        'errors': errors,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_otp_api(request):
    serializer = OTPVerifySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    challenge_id = serializer.validated_data['challenge_id']
    submitted_otp = serializer.validated_data['otp']

    try:
        challenge = OTPChallenge.objects.get(
            id=challenge_id,
            user=request.user,
        )
    except OTPChallenge.DoesNotExist:
        return Response(
            {'error': 'Invalid verification request.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    success, message = verify_otp(challenge, submitted_otp)

    if not success:
        return Response(
            {'error': message},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response({
        'message': message,
        'verified': True,
        'challenge_id': str(challenge.id),
        'channel': challenge.channel,
        'purpose': challenge.purpose,
    }, status=status.HTTP_200_OK)




@api_view(['POST'])
@permission_classes([AllowAny])
def recovery_request(request):
    serializer = AccountRecoveryRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    email = serializer.validated_data['email']

    # Always return an opaque ID, whether the account exists or not.
    challenge_id = str(uuid.uuid4())

    try:
        profile = ParticipantProfile.objects.select_related('user').get(
            email__iexact=email
        )
    except ParticipantProfile.DoesNotExist:
        profile = None

    if profile is not None:
        try:
            challenge = send_otp(
                user=profile.user,
                channel='email',
                purpose='recover_account',
                destination=profile.email,
            )
            challenge_id = str(challenge.id)

        except Exception:
            # Keep the public response consistent.
            logger.exception('Account recovery OTP delivery failed.')

    return Response({
        'message': 'If the account exists, a recovery code will be sent.',
        'challenge_id': challenge_id,
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def recovery_verify(request):
    serializer = AccountRecoveryVerifySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    challenge_id = serializer.validated_data['challenge_id']
    submitted_otp = serializer.validated_data['otp']

    invalid_response = Response(
        {'error': 'Invalid or expired recovery code.'},
        status=status.HTTP_400_BAD_REQUEST
    )

    with transaction.atomic():
        try:
            challenge = OTPChallenge.objects.select_for_update().get(
                id=challenge_id,
                purpose='recover_account',
                channel='email',
            )
        except OTPChallenge.DoesNotExist:
            return invalid_response

        success, message = verify_otp(challenge, submitted_otp)

        if not success:
            return invalid_response

        token = AccountRecoverySession.generate_token()
        selector = secrets.token_hex(16)

        AccountRecoverySession.objects.create(
            user=challenge.user,
            otp_challenge=challenge,
            selector=selector,
            token_hash=make_password(token),
            expires_at=timezone.now() + timedelta(minutes=5),
        )

    return Response({
        'message': 'Recovery verification successful.',
        'recovery_token': f'{selector}.{token}',
        'expires_in': 300,
    }, status=status.HTTP_200_OK)



@api_view(['POST'])
@permission_classes([AllowAny])
def recovery_complete(request):
    serializer = AccountRecoveryCompleteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data
    recovery_token = data['recovery_token']

    try:
        selector, secret = recovery_token.split('.', 1)
    except ValueError:
        return Response(
            {'error': 'Invalid recovery authorization.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():
            recovery = (
                AccountRecoverySession.objects
                .select_for_update()
                .select_related('user')
                .get(
                    selector=selector,
                    is_used=False,
                    expires_at__gt=timezone.now(),
                )
            )

            if not recovery.verify_token(secret):
                return Response(
                    {'error': 'Invalid recovery authorization.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            user = recovery.user
            response_data = {}

            # Lock and consume the OTP challenge.
            challenge = OTPChallenge.objects.select_for_update().get(
                pk=recovery.otp_challenge_id
            )

            challenge.is_used = True
            challenge.save(update_fields=['is_used'])

            # Recover Participant ID.
            if data.get('recover_participant_id'):
                response_data['participant_id'] = user.username

            # Reset password.
            if data.get('new_password'):
                user.set_password(data['new_password'])
                user.save(update_fields=['password'])

                Token.objects.filter(user=user).delete()
                response_data['password_reset'] = True

            # Invalidate every outstanding recovery session.
            AccountRecoverySession.objects.filter(
                user=user,
                is_used=False,
            ).update(is_used=True)

            return Response({
                'message': 'Account recovery completed successfully.',
                **response_data,
            }, status=status.HTTP_200_OK)

    except AccountRecoverySession.DoesNotExist:
        return Response(
            {'error': 'Recovery session expired or already used.'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_participant_id(request):

    serializer = ChangeParticipantIDSerializer(
        data=request.data,
        context={'request': request}
    )
    serializer.is_valid(raise_exception=True)

    with transaction.atomic():
        user = request.user

        user.username = serializer.validated_data['new_participant_id']
        user.save(update_fields=['username'])

        # Revoke old token and issue a fresh one.
        Token.objects.filter(user=user).delete()
        new_token = Token.objects.create(user=user)

    return Response({
        'message': 'Participant ID changed successfully.',
        'participant_id': user.username,
        'token': new_token.key,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):

    serializer = ChangePasswordSerializer(
        data=request.data,
        context={'request': request}
    )
    serializer.is_valid(raise_exception=True)

    with transaction.atomic():
        user = request.user

        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])

        # Revoke all old authentication tokens.
        Token.objects.filter(user=user).delete()
        new_token = Token.objects.create(user=user)

    return Response({
        'message': 'Password changed successfully.',
        'token': new_token.key,
    }, status=status.HTTP_200_OK)
    
