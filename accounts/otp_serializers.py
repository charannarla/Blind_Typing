
from rest_framework import serializers


class OTPRequestSerializer(serializers.Serializer):

    channel = serializers.ChoiceField(
        choices=['email', 'sms', 'both']
    )

    purpose = serializers.ChoiceField(choices=[
        'verify_contact',
        'change_phone',
        'change_participant_id',
        'recover_participant_id',
        'reset_password',
        'change_email',
        
    ])


class OTPVerifySerializer(serializers.Serializer):

    challenge_id = serializers.UUIDField()

    otp = serializers.RegexField(
        regex=r'^\d{6}$'
    )


from django.contrib.auth.password_validation import validate_password


class AccountRecoveryRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class AccountRecoveryVerifySerializer(serializers.Serializer):
    challenge_id = serializers.UUIDField()
    otp = serializers.RegexField(regex=r'^\d{6}$')


class AccountRecoveryCompleteSerializer(serializers.Serializer):
    recovery_token = serializers.CharField()

    recover_participant_id = serializers.BooleanField(
        default=False
    )

    new_password = serializers.CharField(
        write_only=True,
        required=False,
        min_length=8
    )

    confirm_password = serializers.CharField(
        write_only=True,
        required=False
    )

    def validate(self, attrs):
        recover_id = attrs.get('recover_participant_id', False)
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')

        if not recover_id and not new_password:
            raise serializers.ValidationError(
                "Select at least one recovery action."
            )

        if new_password:
            if new_password != confirm_password:
                raise serializers.ValidationError({
                    'confirm_password': 'Passwords do not match.'
                })

            validate_password(new_password)

        elif confirm_password:
            raise serializers.ValidationError({
                'new_password': 'Enter a new password.'
            })

        return attrs
