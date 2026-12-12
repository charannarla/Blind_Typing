
from django.contrib import admin
from .models import ParticipantProfile, OTPChallenge


@admin.register(ParticipantProfile)
class ParticipantProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'full_name',
        'registration_number',
        'college_name',
        'email',
        'phone',
    )

    search_fields = (
        'user__username',
        'full_name',
        'registration_number',
        'email',
        'phone',
    )


@admin.register(OTPChallenge)
class OTPChallengeAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'channel',
        'purpose',
        'created_at',
        'expires_at',
        'attempts',
        'is_verified',
        'is_used',
    )

    list_filter = (
        'channel',
        'purpose',
        'is_verified',
        'is_used',
    )

    readonly_fields = (
        'id',
        'created_at',
        'code_hash',
        'destination',
    )

    search_fields = (
        'destination',
        'user__username',
    )
