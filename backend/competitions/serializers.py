
from django.contrib.auth.hashers import make_password
from rest_framework import serializers

from .models import CompetitionRoom, CompetitionParticipant


class CompetitionRoomSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True
    )

    class Meta:
        model = CompetitionRoom
        fields = [
            'room_code',
            'room_name',
            'host_name',
            'password',
            'passage',
            'duration',
            'start_mode',
            'status',
            'created_at',
        ]

        read_only_fields = [
            'room_code',
            'status',
            'created_at',
        ]

    def validate_duration(self, value):
        if not 15 <= value <= 3600:
            raise serializers.ValidationError(
                "Duration must be between 15 and 3600 seconds."
            )
        return value

    def validate_room_name(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Room name cannot be empty."
            )
        return value.strip()

    def validate_host_name(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Host name cannot be empty."
            )
        return value.strip()

    def validate_passage(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Passage cannot be empty."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop('password', '')

        if password:
            validated_data['password'] = make_password(password)

        return CompetitionRoom.objects.create(**validated_data)


class CompetitionParticipantSerializer(serializers.ModelSerializer):

    class Meta:
        model = CompetitionParticipant
        fields = [
            'id',
            'room',
            'participant_name',
            'is_host',
            'joined_at',
            'is_active',
        ]

        read_only_fields = [
            'id',
            'is_host',
            'joined_at',
            'is_active'
        ]

from .models import CompetitionResult


class CompetitionResultSerializer(serializers.ModelSerializer):

    class Meta:
        model = CompetitionResult

        fields = [
            'id',
            'room',
            'participant',
            'gross_wpm',
            'net_wpm',
            'accuracy',
            'correct_chars',
            'incorrect_chars',
            'total_chars',
            'completion_time',
            'rank',
            'submitted_at',
            'manual_errors',
            'mistake_corrections',
        ]

        read_only_fields = [
            'id',
            'rank',
            'submitted_at',
            'manual_errors',
            'mistake_corrections',
            
        ]