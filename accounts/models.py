
from django.db import models
from django.contrib.auth.models import User



class ParticipantProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='participant_profile'
    )

    full_name = models.CharField(max_length=150)

    registration_number = models.CharField(
        max_length=30,
        unique=True
    )

    college_name = models.CharField(max_length=200)

    phone = models.CharField(max_length=15)

    email = models.EmailField(unique=True)

    branch = models.CharField(max_length=50)

    section = models.CharField(max_length=20)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.registration_number})"

import uuid

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class OTPChallenge(models.Model):

    CHANNEL_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
    ]

    PURPOSE_CHOICES = [
    ('verify_contact', 'Verify Contact'),
    ('change_phone', 'Change Phone'),
    ('change_participant_id', 'Change Participant ID'),
    ('recover_participant_id', 'Recover Participant ID'),
    ('reset_password', 'Reset Password'),
    ('change_email', 'Change Email'),
    ('recover_account', 'Recover Account'),
     ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
       related_name='account_otp_challenges'
    )

    channel = models.CharField(
        max_length=10,
        choices=CHANNEL_CHOICES
    )

    purpose = models.CharField(
        max_length=30,
        choices=PURPOSE_CHOICES
    )

    destination = models.CharField(max_length=254)

    code_hash = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)

    expires_at = models.DateTimeField()

    last_sent_at = models.DateTimeField(default=timezone.now)

    attempts = models.PositiveSmallIntegerField(default=0)

    is_verified = models.BooleanField(default=False)

    is_used = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.purpose} - {self.channel} - {self.id}'

    @property
    def is_expired(self):
       return timezone.now() >= self.expires_at


import secrets
from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from datetime import timedelta
import secrets

def generate_recovery_selector():
    return secrets.token_hex(16)
class AccountRecoverySession(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recovery_sessions'
    )

    otp_challenge = models.OneToOneField(
        OTPChallenge,
        on_delete=models.CASCADE,
        related_name='recovery_session'
    )

    selector = models.CharField(
    max_length=32,
    unique=True,
    null=True,
    blank=True
    )

    token_hash = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)

    expires_at = models.DateTimeField()

    is_used = models.BooleanField(default=False)

    @staticmethod
    def generate_token():
        return secrets.token_urlsafe(32)

    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at

    def verify_token(self, token):
        return check_password(token, self.token_hash)

    def __str__(self):
        return f"Recovery session - {self.user.username}"
