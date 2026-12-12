
from rest_framework import serializers
from .models import CompetitionRoom


class CompetitionRoomSerializer(serializers.ModelSerializer):

    class Meta:
        model = CompetitionRoom

        fields = [
            'id',
            'room_code',
            'room_name',
            'host_name',
            'passage',
            'duration',
            'start_mode',
            'status',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'room_code',
            'status',
            'created_at',
        ]
