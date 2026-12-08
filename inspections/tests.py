from datetime import date

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from industries.models import IndustrialUnit
from .models import Inspection


class InspectionTests(TestCase):
    def setUp(self):
        self.inspector = User.objects.create_user(
            username='inspector', password='Testpass123!',
            role=User.Roles.INSPECTOR, email='inspector@example.com',
        )
        self.unit_owner = User.objects.create_user(
            username='owner', password='Testpass123!',
            role=User.Roles.INDUSTRIALIST, email='owner@example.com',
        )
        self.unit = IndustrialUnit.objects.create(
            owner=self.unit_owner, name='Unit A', business_type='Pvt',
            industry_category='Auto', registered_address='Addr', state='MH',
            district='Pune', pincode='411001', investment_amount=100000,
            number_of_employees=10, contact_person='A', contact_phone='1',
            contact_email='a@a.com',
        )
        self.inspection = Inspection.objects.create(
            industrial_unit=self.unit, inspector=self.inspector,
            scheduled_date=date.today(), checklist=[
                {'item': 'Fire extinguisher present', 'compliant': True},
            ],
        )

    def test_inspector_can_clear_checklist(self):
        self.client.force_login(self.inspector)

        response = self.client.post(
            reverse('inspections:detail', args=[self.inspection.pk]),
            {'status': Inspection.Status.IN_PROGRESS, 'checklist_items': ''},
        )

        self.assertRedirects(
            response, reverse('inspections:detail', args=[self.inspection.pk]),
        )
        self.inspection.refresh_from_db()
        self.assertEqual(self.inspection.checklist, [])
