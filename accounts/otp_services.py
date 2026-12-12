import secrets

from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.core.exceptions import ImproperlyConfigured
from django.utils import timezone

from .models import OTPChallenge


OTP_LENGTH = 6
OTP_EXPIRY_MINUTES = 5
OTP_MAX_ATTEMPTS = 5
OTP_RESEND_SECONDS = 60


def generate_otp():
    return ''.join(
        str(secrets.randbelow(10))
        for _ in range(OTP_LENGTH)
    )


def deliver_email_otp(destination, otp):
    send_mail(
        subject='BLIND TYPE - Verification Code',
        message=(
            f'Your BLIND TYPE verification code is {otp}.\n\n'
            f'This code expires in {OTP_EXPIRY_MINUTES} minutes. '
            'Do not share it with anyone.'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[destination],
        fail_silently=False,
    )


def deliver_sms_otp(destination, otp):
    """
    Connect your SMS provider here.

    This intentionally fails until a real SMS gateway is configured.
    Never silently pretend that an SMS was sent.
    """
    raise ImproperlyConfigured(
        'SMS delivery is not configured. Connect an SMS gateway first.'
    )


def send_otp(user, channel, purpose, destination):
    if channel not in ('email', 'sms'):
        raise ValueError('Unsupported OTP channel.')

    now = timezone.now()

    # Prevent rapid repeated requests for the same user, purpose and channel.
    recent = OTPChallenge.objects.filter(
        user=user,
        channel=channel,
        purpose=purpose,
        created_at__gte=now - timedelta(seconds=OTP_RESEND_SECONDS),
        is_used=False,
    ).exists()

    if recent:
        raise ValueError('Please wait 60 seconds before requesting another code.')

    otp = generate_otp()

    challenge = OTPChallenge.objects.create(
        user=user,
        channel=channel,
        purpose=purpose,
        destination=destination,
        code_hash=make_password(otp),
        expires_at=now + timedelta(minutes=OTP_EXPIRY_MINUTES),
        last_sent_at=now,
    )

    try:
        if channel == 'email':
            deliver_email_otp(destination, otp)
        else:
            deliver_sms_otp(destination, otp)
    except Exception:
        # Do not leave an unusable challenge active if delivery fails.
        challenge.delete()
        raise

    return challenge


def verify_otp(challenge, submitted_otp):
    if challenge.is_used:
        return False, 'This code has already been used.'

    if challenge.is_expired:
        return False, 'This code has expired.'

    if challenge.is_verified:
        return False, 'This code has already been verified.'

    if challenge.attempts >= OTP_MAX_ATTEMPTS:
        return False, 'Too many incorrect attempts. Request a new code.'

    challenge.attempts += 1

    if check_password(submitted_otp, challenge.code_hash):
        challenge.is_verified = True
        challenge.save(update_fields=['attempts', 'is_verified'])
        return True, 'OTP verified successfully.'

    challenge.save(update_fields=['attempts'])
    return False, 'Incorrect verification code.'