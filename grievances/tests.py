from django.test import TestCase
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from accounts.models import User
from .models import Grievance, GrievanceMessage


class GrievanceAdminTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin', password='Testpass123!',
            role=User.Roles.ADMIN, email='admin@example.com',
        )
        self.submitter = User.objects.create_user(
            username='submitter', password='Testpass123!',
            role=User.Roles.INDUSTRIALIST, email='submitter@example.com',
        )
        self.grievance = Grievance.objects.create(
            submitted_by=self.submitter, category='Application',
            subject='Delayed review', description='No update received.',
        )

    def test_invalid_status_is_reported_without_changing_grievance(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse('grievances:admin_detail', args=[self.grievance.pk]),
            {'status': 'not-a-status'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid grievance status.')
        self.grievance.refresh_from_db()
        self.assertEqual(self.grievance.status, Grievance.Status.OPEN)

    def test_conversation_query_count_does_not_grow_per_message(self):
        GrievanceMessage.objects.create(
            grievance=self.grievance, sender=self.submitter, message='First reply',
        )
        self.client.force_login(self.admin)
        url = reverse('grievances:admin_detail', args=[self.grievance.pk])

        with CaptureQueriesContext(connection) as one_message:
            self.client.get(url)

        GrievanceMessage.objects.create(
            grievance=self.grievance, sender=self.submitter, message='Second reply',
        )
        with CaptureQueriesContext(connection) as two_messages:
            self.client.get(url)

        self.assertEqual(
            len(two_messages), len(one_message),
            'Conversation rendering should not query separately for each message.',
        )
