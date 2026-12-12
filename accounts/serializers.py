
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers

from .models import ParticipantProfile


class RegisterSerializer(serializers.Serializer):

    participant_id = serializers.CharField(max_length=50)

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    full_name = serializers.CharField(max_length=150)
    registration_number = serializers.CharField(max_length=30)
    college_name = serializers.CharField(max_length=200)
    phone = serializers.CharField(max_length=15)
    email = serializers.EmailField()
    branch = serializers.CharField(max_length=50)
    section = serializers.CharField(max_length=20)

    def validate_participant_id(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "Participant ID already exists."
            )
        return value

    def validate_registration_number(self, value):
        if ParticipantProfile.objects.filter(
            registration_number__iexact=value
        ).exists():
            raise serializers.ValidationError(
                "Registration number already exists."
            )
        return value

    def validate_email(self, value):
        if ParticipantProfile.objects.filter(
            email__iexact=value
        ).exists():
            raise serializers.ValidationError(
                "Email already registered."
            )

        return value

    @transaction.atomic
    def create(self, validated_data):

        participant_id = validated_data.pop('participant_id')
        password = validated_data.pop('password')

        user = User.objects.create_user(
            username=participant_id,
            password=password,
            email=validated_data['email']
        )

        profile = ParticipantProfile.objects.create(
            user=user,
            **validated_data
        )

        return profile


class ParticipantProfileSerializer(serializers.ModelSerializer):

    participant_id = serializers.CharField(
        source='user.username',
        read_only=True
    )

    phone_masked = serializers.SerializerMethodField()

    class Meta:
        model = ParticipantProfile

        fields = [
            'participant_id',
            'full_name',
            'registration_number',
            'college_name',
            'phone_masked',
            'email',
            'branch',
            'section',
        ]

        read_only_fields = [
            'participant_id',
            'registration_number',
            'phone_masked',
            'email',
        ]

    def get_phone_masked(self, obj):

        phone = obj.phone

        if len(phone) >= 4:
            return f"******{phone[-4:]}"

        return "******"


from django.contrib.auth.password_validation import validate_password


class ChangeParticipantIDSerializer(serializers.Serializer):

    current_password = serializers.CharField(write_only=True)

    new_participant_id = serializers.CharField(
        max_length=50,
        trim_whitespace=True
    )

    def validate(self, attrs):
        user = self.context['request'].user

        if not user.check_password(attrs['current_password']):
            raise serializers.ValidationError({
                'current_password': 'Current password is incorrect.'
            })

        new_id = attrs['new_participant_id']

        if new_id.lower() == user.username.lower():
            raise serializers.ValidationError({
                'new_participant_id': 'This is already your Participant ID.'
            })

        if User.objects.filter(username__iexact=new_id).exists():
            raise serializers.ValidationError({
                'new_participant_id': 'Participant ID already exists.'
            })

        return attrs


class ChangePasswordSerializer(serializers.Serializer):

    current_password = serializers.CharField(write_only=True)

    new_password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = self.context['request'].user

        if not user.check_password(attrs['current_password']):
            raise serializers.ValidationError({
                'current_password': 'Current password is incorrect.'
            })

        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': 'Passwords do not match.'
            })

        if user.check_password(attrs['new_password']):
            raise serializers.ValidationError({
                'new_password': 'Choose a different password.'
            })

        validate_password(attrs['new_password'], user)

        return attrs
