
from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase
from django.contrib.auth.models import User
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ImproperlyConfigured
from django.utils import timezone

from .models import OTPChallenge
from .otp_services import (
    generate_otp,
    send_otp,
    verify_otp,
    OTP_MAX_ATTEMPTS,
)
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework.authtoken.models import Token

from .models import AccountRecoverySession, ParticipantProfile


class OTPGenerationTests(TestCase):

    def test_otp_is_six_digits(self):
        otp = generate_otp()

        self.assertEqual(len(otp), 6)
        self.assertTrue(otp.isdigit())

    def test_otp_is_string(self):
        otp = generate_otp()

        self.assertIsInstance(otp, str)


class OTPSendTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='charan_test',
            email='charan@example.com',
            password='TestPassword123!'
        )

    @patch('accounts.otp_services.deliver_email_otp')
    @patch('accounts.otp_services.generate_otp')
    def test_email_otp_is_created_and_hashed(
        self, mock_generate, mock_delivery
    ):
        mock_generate.return_value = '123456'

        challenge = send_otp(
            user=self.user,
            channel='email',
            purpose='verify_contact',
            destination='charan@example.com'
        )

        self.assertIsInstance(challenge, OTPChallenge)
        self.assertTrue(
            check_password('123456', challenge.code_hash)
        )
        self.assertNotEqual(challenge.code_hash, '123456')

        mock_delivery.assert_called_once_with(
            'charan@example.com',
            '123456'
        )

    @patch('accounts.otp_services.deliver_email_otp')
    @patch('accounts.otp_services.generate_otp')
    def test_resend_within_cooldown_is_rejected(
        self, mock_generate, mock_delivery
    ):
        mock_generate.return_value = '123456'

        send_otp(
            self.user,
            'email',
            'verify_contact',
            'charan@example.com'
        )

        with self.assertRaises(ValueError):
            send_otp(
                self.user,
                'email',
                'verify_contact',
                'charan@example.com'
            )

        self.assertEqual(OTPChallenge.objects.count(), 1)

    def test_sms_delivery_failure_removes_challenge(self):
        with self.assertRaises(ImproperlyConfigured):
            send_otp(
                self.user,
                'sms',
                'verify_contact',
                '9876543210'
            )

        self.assertEqual(OTPChallenge.objects.count(), 0)

    def test_unsupported_channel_is_rejected(self):
        with self.assertRaises(ValueError):
            send_otp(
                self.user,
                'whatsapp',
                'verify_contact',
                'charan@example.com'
            )

        self.assertEqual(OTPChallenge.objects.count(), 0)

    @patch('accounts.otp_services.deliver_email_otp')
    @patch('accounts.otp_services.generate_otp')
    def test_email_delivery_failure_removes_challenge(
        self, mock_generate, mock_delivery
    ):
        mock_generate.return_value = '123456'
        mock_delivery.side_effect = RuntimeError('Email failed')

        with self.assertRaises(RuntimeError):
            send_otp(
                self.user,
                'email',
                'verify_contact',
                'charan@example.com'
            )

        self.assertEqual(OTPChallenge.objects.count(), 0)


class OTPVerificationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='otp_user',
            password='TestPassword123!'
        )

    def create_challenge(
        self,
        otp='123456',
        expires_at=None,
        attempts=0,
        is_verified=False,
        is_used=False,
    ):
        from django.contrib.auth.hashers import make_password

        return OTPChallenge.objects.create(
            user=self.user,
            channel='email',
            purpose='verify_contact',
            destination='charan@example.com',
            code_hash=make_password(otp),
            expires_at=expires_at or (
                timezone.now() + timedelta(minutes=5)
            ),
            attempts=attempts,
            is_verified=is_verified,
            is_used=is_used,
        )

    def test_correct_otp_is_accepted(self):
        challenge = self.create_challenge()

        success, message = verify_otp(challenge, '123456')

        self.assertTrue(success)
        self.assertEqual(message, 'OTP verified successfully.')

        challenge.refresh_from_db()

        self.assertTrue(challenge.is_verified)
        self.assertEqual(challenge.attempts, 1)

    def test_incorrect_otp_is_rejected(self):
        challenge = self.create_challenge()

        success, message = verify_otp(challenge, '999999')

        self.assertFalse(success)
        self.assertEqual(message, 'Incorrect verification code.')

        challenge.refresh_from_db()

        self.assertEqual(challenge.attempts, 1)
        self.assertFalse(challenge.is_verified)

    def test_expired_otp_is_rejected(self):
        challenge = self.create_challenge(
            expires_at=timezone.now() - timedelta(minutes=1)
        )

        success, message = verify_otp(challenge, '123456')

        self.assertFalse(success)
        self.assertEqual(message, 'This code has expired.')

        challenge.refresh_from_db()

        self.assertEqual(challenge.attempts, 0)

    def test_used_otp_is_rejected(self):
        challenge = self.create_challenge(is_used=True)

        success, message = verify_otp(challenge, '123456')

        self.assertFalse(success)
        self.assertEqual(message, 'This code has already been used.')

    def test_already_verified_otp_is_rejected(self):
        challenge = self.create_challenge(is_verified=True)

        success, message = verify_otp(challenge, '123456')

        self.assertFalse(success)
        self.assertEqual(message, 'This code has already been verified.')

    def test_maximum_attempts_are_enforced(self):
        challenge = self.create_challenge(
            attempts=OTP_MAX_ATTEMPTS
        )

        success, message = verify_otp(challenge, '999999')

        self.assertFalse(success)
        self.assertEqual(
            message,
            'Too many incorrect attempts. Request a new code.'
        )

        challenge.refresh_from_db()

        self.assertEqual(challenge.attempts, OTP_MAX_ATTEMPTS)

    def test_incorrect_attempts_increment(self):
        challenge = self.create_challenge()

        for expected_attempt in range(1, OTP_MAX_ATTEMPTS + 1):
            success, message = verify_otp(
                challenge,
                '999999'
            )

            self.assertFalse(success)

            challenge.refresh_from_db()

            self.assertEqual(
                challenge.attempts,
                expected_attempt
            )

    def test_correct_otp_after_failed_attempts_is_accepted(self):
        challenge = self.create_challenge(attempts=2)

        success, message = verify_otp(challenge, '123456')

        self.assertTrue(success)

        challenge.refresh_from_db()

        self.assertTrue(challenge.is_verified)
        self.assertEqual(challenge.attempts, 3)



class AccountRecoveryTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='recovery_user',
            email='recovery@example.com',
            password='OldPassword123!'
        )

        self.profile = ParticipantProfile.objects.create(
            user=self.user,
            full_name='Recovery User',
            registration_number='REC001',
            college_name='Test College',
            phone='9876543210',
            email='recovery@example.com',
            branch='CSE',
            section='A'
        )

        self.request_url = '/api/accounts/recovery/request/'
        self.verify_url = '/api/accounts/recovery/verify/'
        self.complete_url = '/api/accounts/recovery/complete/'

    @patch('accounts.views.send_otp')
    def test_recovery_request_registered_email(self, mock_send):
        from unittest.mock import Mock

        mock_challenge = Mock()
        mock_challenge.id = '12345678-1234-5678-1234-567812345678'
        mock_send.return_value = mock_challenge

        response = self.client.post(
            self.request_url,
            {'email': 'recovery@example.com'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('challenge_id', response.data)
        mock_send.assert_called_once()

    @patch('accounts.views.send_otp')
    def test_recovery_request_unknown_email(self, mock_send):
        response = self.client.post(
            self.request_url,
            {'email': 'unknown@example.com'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('challenge_id', response.data)
        mock_send.assert_not_called()

    def test_recovery_request_response_is_generic(self):
        unknown_response = self.client.post(
            self.request_url,
            {'email': 'unknown@example.com'},
            format='json'
        )

        with patch('accounts.views.send_otp') as mock_send:
            from unittest.mock import Mock

            challenge = Mock()
            challenge.id = '12345678-1234-5678-1234-567812345678'
            mock_send.return_value = challenge

            known_response = self.client.post(
                self.request_url,
                {'email': 'recovery@example.com'},
                format='json'
            )

        self.assertEqual(
            unknown_response.data['message'],
            known_response.data['message']
        )

    def create_recovery_challenge(self, otp='123456'):
        from django.contrib.auth.hashers import make_password

        return OTPChallenge.objects.create(
            user=self.user,
            channel='email',
            purpose='recover_account',
            destination=self.profile.email,
            code_hash=make_password(otp),
            expires_at=timezone.now() + timedelta(minutes=5)
        )

    def test_recovery_verify_invalid_challenge(self):
        import uuid

        response = self.client.post(
            self.verify_url,
            {
                'challenge_id': str(uuid.uuid4()),
                'otp': '123456'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data['error'],
            'Invalid or expired recovery code.'
        )

    def test_recovery_verify_incorrect_otp(self):
        challenge = self.create_recovery_challenge()

        response = self.client.post(
            self.verify_url,
            {
                'challenge_id': str(challenge.id),
                'otp': '999999'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        challenge.refresh_from_db()
        self.assertEqual(challenge.attempts, 1)

    def test_recovery_verify_success(self):
        challenge = self.create_recovery_challenge()

        response = self.client.post(
            self.verify_url,
            {
                'challenge_id': str(challenge.id),
                'otp': '123456'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('recovery_token', response.data)

        challenge.refresh_from_db()
        self.assertTrue(challenge.is_verified)

        self.assertTrue(
            AccountRecoverySession.objects.filter(
                otp_challenge=challenge
            ).exists()
        )

    def create_recovery_session(self):
        from django.contrib.auth.hashers import make_password

        challenge = self.create_recovery_challenge()

        challenge.is_verified = True
        challenge.save(update_fields=['is_verified'])

        secret = AccountRecoverySession.generate_token()
        selector = 'a' * 32

        recovery = AccountRecoverySession.objects.create(
            user=self.user,
            otp_challenge=challenge,
            selector=selector,
            token_hash=make_password(secret),
            expires_at=timezone.now() + timedelta(minutes=5)
        )

        return recovery, f'{selector}.{secret}'

    def test_password_reset_success(self):
        recovery, token = self.create_recovery_session()

        response = self.client.post(
            self.complete_url,
            {
                'recovery_token': token,
                'new_password': 'NewPassword123!',
                'confirm_password': 'NewPassword123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewPassword123!'))

        recovery.refresh_from_db()
        self.assertTrue(recovery.is_used)

        recovery.otp_challenge.refresh_from_db()
        self.assertTrue(recovery.otp_challenge.is_used)

    def test_participant_id_recovery(self):
        recovery, token = self.create_recovery_session()

        response = self.client.post(
            self.complete_url,
            {
                'recovery_token': token,
                'recover_participant_id': True
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data['participant_id'],
            self.user.username
        )

    def test_recovery_token_cannot_be_reused(self):
        recovery, token = self.create_recovery_session()

        payload = {
            'recovery_token': token,
            'recover_participant_id': True
        }

        first_response = self.client.post(
            self.complete_url, payload, format='json'
        )

        second_response = self.client.post(
            self.complete_url, payload, format='json'
        )

        self.assertEqual(first_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_expired_recovery_session_rejected(self):
        recovery, token = self.create_recovery_session()

        recovery.expires_at = timezone.now() - timedelta(minutes=1)
        recovery.save(update_fields=['expires_at'])

        response = self.client.post(
            self.complete_url,
            {
                'recovery_token': token,
                'recover_participant_id': True
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_other_recovery_sessions_are_invalidated(self):
        first, first_token = self.create_recovery_session()

        # A second session needs a different OTP challenge.
        second_challenge = self.create_recovery_challenge('654321')

        second = AccountRecoverySession.objects.create(
            user=self.user,
            otp_challenge=second_challenge,
            selector='b' * 32,
            token_hash='unused',
            expires_at=timezone.now() + timedelta(minutes=5)
        )

        response = self.client.post(
            self.complete_url,
            {
                'recovery_token': first_token,
                'recover_participant_id': True
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        second.refresh_from_db()
        self.assertTrue(second.is_used)

    def test_password_reset_revokes_old_authentication_token(self):
        old_token, _ = Token.objects.get_or_create(user=self.user)

        recovery, token = self.create_recovery_session()

        response = self.client.post(
            self.complete_url,
            {
                'recovery_token': token,
                'new_password': 'NewPassword123!',
                'confirm_password': 'NewPassword123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(
            Token.objects.filter(key=old_token.key).exists()
        )
