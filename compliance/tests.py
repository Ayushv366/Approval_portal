from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from industries.models import IndustrialUnit
from .models import ComplianceRecord, ComplianceRule


def make_unit(owner, name='Unit A'):
    return IndustrialUnit.objects.create(
        owner=owner, name=name, business_type='Pvt', industry_category='Auto',
        registered_address='Addr', state='MH', district='Pune', pincode='411001',
        investment_amount=100000, number_of_employees=10, contact_person='A',
        contact_phone='1', contact_email='a@a.com',
    )


class ComplianceTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='own', password='Testpass123!',
            role=User.Roles.INDUSTRIALIST, email='own@x.com')
        self.other = User.objects.create_user(
            username='oth', password='Testpass123!',
            role=User.Roles.INDUSTRIALIST, email='oth@x.com')
        self.admin = User.objects.create_user(
            username='adm', password='Testpass123!',
            role=User.Roles.ADMIN, email='adm@x.com')
        self.officer = User.objects.create_user(
            username='off', password='Testpass123!',
            role=User.Roles.OFFICER, email='off@x.com')

        self.unit = make_unit(self.owner)
        self.other_unit = make_unit(self.other, name='Unit B')
        self.rule = ComplianceRule.objects.create(title='Fire NOC', severity='high')

    def make_record(self, unit=None, **kwargs):
        defaults = dict(
            industrial_unit=unit or self.unit,
            compliance_rule=self.rule,
            due_date=date.today() + timedelta(days=30),
        )
        defaults.update(kwargs)
        return ComplianceRecord.objects.create(**defaults)

    def test_page_requires_login(self):
        res = self.client.get(reverse('compliance:my_compliance'))
        self.assertEqual(res.status_code, 302)
        self.assertIn('/login/', res.url)

    def test_officer_cannot_open_applicant_page(self):
        self.client.force_login(self.officer)
        res = self.client.get(reverse('compliance:my_compliance'))
        self.assertEqual(res.status_code, 302)

    def test_lists_only_own_records(self):
        mine = self.make_record()
        theirs = self.make_record(unit=self.other_unit)
        self.client.force_login(self.owner)
        res = self.client.get(reverse('compliance:my_compliance'))
        self.assertEqual(res.status_code, 200)
        records = list(res.context['records'])
        self.assertIn(mine, records)
        self.assertNotIn(theirs, records)

    def test_overdue_record_is_marked_on_view(self):
        rec = self.make_record(due_date=date.today() - timedelta(days=5))
        self.client.force_login(self.owner)
        self.client.get(reverse('compliance:my_compliance'))
        rec.refresh_from_db()
        self.assertEqual(rec.status, ComplianceRecord.Status.OVERDUE)

    def test_expired_record_is_marked_on_view(self):
        rec = self.make_record(
            due_date=date.today() + timedelta(days=10),
            expiry_date=date.today() - timedelta(days=1))
        self.client.force_login(self.owner)
        self.client.get(reverse('compliance:my_compliance'))
        rec.refresh_from_db()
        self.assertEqual(rec.status, ComplianceRecord.Status.EXPIRED)

    def test_renew_extends_due_date_by_a_year(self):
        rec = self.make_record(status=ComplianceRecord.Status.OVERDUE,
                               due_date=date.today() - timedelta(days=1))
        old_due = rec.due_date
        self.client.force_login(self.owner)
        res = self.client.post(reverse('compliance:renew_record', args=[rec.pk]))
        self.assertEqual(res.status_code, 302)
        rec.refresh_from_db()
        self.assertEqual(rec.status, ComplianceRecord.Status.COMPLIANT)
        self.assertEqual(rec.due_date.year, old_due.year + 1)
        self.assertEqual(rec.last_renewed_at, date.today())

    def test_cannot_renew_another_owners_record(self):
        rec = self.make_record(unit=self.other_unit)
        self.client.force_login(self.owner)
        res = self.client.post(reverse('compliance:renew_record', args=[rec.pk]))
        self.assertEqual(res.status_code, 404)

    def test_create_record_rejects_another_owners_unit(self):
        self.client.force_login(self.owner)
        res = self.client.post(reverse('compliance:create_record'), {
            'industrial_unit': self.other_unit.pk,
            'compliance_rule': self.rule.pk,
            'due_date': (date.today() + timedelta(days=30)).isoformat(),
            'status': ComplianceRecord.Status.PENDING,
        })
        self.assertEqual(res.status_code, 200)  # form re-rendered, not saved
        self.assertEqual(ComplianceRecord.objects.count(), 0)

    def test_create_record_for_own_unit(self):
        self.client.force_login(self.owner)
        res = self.client.post(reverse('compliance:create_record'), {
            'industrial_unit': self.unit.pk,
            'compliance_rule': self.rule.pk,
            'due_date': (date.today() + timedelta(days=30)).isoformat(),
            'status': ComplianceRecord.Status.PENDING,
        })
        self.assertEqual(res.status_code, 302)
        self.assertEqual(ComplianceRecord.objects.count(), 1)

    def test_admin_rules_requires_admin(self):
        url = reverse('compliance:admin_rules')
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_admin_can_create_rule(self):
        self.client.force_login(self.admin)
        res = self.client.post(reverse('compliance:admin_rules'), {
            'title': 'Pollution Consent',
            'severity': ComplianceRule.Severity.MEDIUM,
            'is_active': True,
        })
        self.assertEqual(res.status_code, 302)
        self.assertTrue(ComplianceRule.objects.filter(title='Pollution Consent').exists())
