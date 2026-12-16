
import secrets
import string
import uuid
from django.utils import timezone

from django.db import models


def generate_room_code():
    characters = string.ascii_uppercase + string.digits

    while True:
        code = ''.join(
            secrets.choice(characters)
            for _ in range(8)
        )

        if not CompetitionRoom.objects.filter(
            room_code=code
        ).exists():
            return code


class CompetitionRoom(models.Model):
    conductor = models.ForeignKey(
        'auth.User',
        on_delete=models.PROTECT,
        related_name='official_competitions',
        null=True,
        blank=True
     )

    START_MODE_CHOICES = [
        ('together', 'Together'),
        ('individual', 'Individual'),
    ]

    STATUS_CHOICES = [
        ('waiting', 'Waiting'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    room_code = models.CharField(
        max_length=8,
        unique=True,
        default=generate_room_code
    )
     
    room_name = models.CharField(max_length=100)

    host_name = models.CharField(max_length=50)

    password = models.CharField(
        max_length=128,
        blank=True
    )
    started_at = models.DateTimeField(null=True, blank=True)

    passage = models.TextField()

    duration = models.PositiveIntegerField(default=60)

    start_mode = models.CharField(
        max_length=20,
        choices=START_MODE_CHOICES,
        default='together'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='waiting'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.room_name} ({self.room_code})"



class CompetitionParticipant(models.Model):

    room = models.ForeignKey(
        CompetitionRoom,
        on_delete=models.CASCADE,
        related_name='participants'
    )

    user = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='competition_participations'
    )

    participant_name = models.CharField(max_length=50)

    is_host = models.BooleanField(default=False)

    started_at = models.DateTimeField(null=True, blank=True)
    
    joined_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['room', 'participant_name'],
                name='unique_participant_per_room'
            ),
            models.UniqueConstraint(
                fields=['room', 'user'],
                condition=models.Q(user__isnull=False),
                name='unique_user_per_room'
            )
        ]

    def __str__(self):
        return f"{self.participant_name} - {self.room.room_code}"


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
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Nullable because a recovery request may begin before we identify the user.
    user = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
       related_name='competition_otp_challenges'
    )

    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES)
    purpose = models.CharField(max_length=30, choices=PURPOSE_CHOICES)

    # Destination used for delivery. Do not expose this field in API responses.
    destination = models.CharField(max_length=254)

    # Store only the hashed OTP.
    code_hash = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    last_sent_at = models.DateTimeField(default=timezone.now)

    attempts = models.PositiveSmallIntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    is_used = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['purpose', 'channel', 'created_at']),
            models.Index(fields=['destination', 'purpose']),
        ]

    def __str__(self):
        return f'{self.purpose} - {self.channel} - {self.id}'

    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at


class CompetitionResult(models.Model):

    room = models.ForeignKey(
        CompetitionRoom,
        on_delete=models.CASCADE,
        related_name='results'
    )

    participant = models.ForeignKey(
        CompetitionParticipant,
        on_delete=models.CASCADE,
        related_name='results'
    )

    gross_wpm = models.FloatField(default=0)
    net_wpm = models.FloatField(default=0)

    accuracy = models.FloatField(default=0)

    correct_chars = models.PositiveIntegerField(default=0)
    incorrect_chars = models.PositiveIntegerField(default=0)
    total_chars = models.PositiveIntegerField(default=0)
    manual_errors = models.PositiveIntegerField(default=0)
    mistake_corrections = models.PositiveIntegerField(default=0)

    completion_time = models.FloatField(default=0)
    is_completed = models.BooleanField(default=False)

    speed_decision = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('disqualified', 'Disqualified'),
        ],
        default='pending'
    )

    speed_points = models.FloatField(default=0)

    final_score = models.FloatField(default=0)

    rank = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['room', 'participant'],
                name='unique_competition_result'
            )
        ]

        ordering = ['rank', '-net_wpm']

    def __str__(self):
        return (
            f"{self.participant.participant_name} "
            f"- Rank {self.rank}"
        )    