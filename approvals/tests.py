from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from departments.models import Department
from industries.models import IndustrialUnit
from workflows.models import DepartmentalReview
from .models import Application, ApprovalType


class WorkflowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ind', password='Testpass123!', role=User.Roles.INDUSTRIALIST, email='ind@x.com')
        self.officer = User.objects.create_user(username='off', password='Testpass123!', role=User.Roles.OFFICER, email='off@x.com')
        self.dept_env = Department.objects.create(name='Environment', code='ENV')
        self.dept_fire = Department.objects.create(name='Fire', code='FIRE')
        self.officer.profile.department = self.dept_env
        self.officer.profile.save()
        self.unit = IndustrialUnit.objects.create(
            owner=self.user, name='Unit A', business_type='Pvt', industry_category='Auto', registered_address='Addr',
            state='MH', district='Pune', pincode='411001', investment_amount=100000, number_of_employees=10,
            contact_person='A', contact_phone='1', contact_email='a@a.com'
        )
        self.approval = ApprovalType.objects.create(name='NOC', department=self.dept_env, description='d', application_fee=100, estimated_processing_days=10)
        self.approval.workflow_departments.set([self.dept_env, self.dept_fire])

    def test_submit_creates_departmental_reviews(self):
        self.client.force_login(self.user)
        session = self.client.session
        app = Application.objects.create(applicant=self.user, industrial_unit=self.unit, approval_type=self.approval, status=Application.Status.DRAFT, form_data={'project_description':'x','proposed_activity':'y'})
        session['application_draft_id'] = app.pk
        session.save()
        res = self.client.post('/approvals/apply/?step=4', follow=False, HTTP_HOST='localhost')
        self.assertEqual(res.status_code, 302)
        app.refresh_from_db()
        self.assertEqual(app.status, Application.Status.UNDER_REVIEW)
        self.assertEqual(app.departmental_reviews.count(), 2)

    def test_invalid_application_step_redirects_to_catalogue(self):
        self.client.force_login(self.user)
        for step in ('invalid', '0', '5'):
            with self.subTest(step=step):
                response = self.client.get(reverse('approvals:apply'), {'step': step})
                self.assertRedirects(response, reverse('approvals:catalogue'))

    def test_officer_review_recomputes(self):
        app = Application.objects.create(applicant=self.user, industrial_unit=self.unit, approval_type=self.approval, status=Application.Status.UNDER_REVIEW, form_data={'project_description':'x'})
        r1 = DepartmentalReview.objects.create(application=app, department=self.dept_env, status=DepartmentalReview.Status.PENDING)
        r2 = DepartmentalReview.objects.create(application=app, department=self.dept_fire, status=DepartmentalReview.Status.APPROVED)
        self.client.force_login(self.officer)
        res = self.client.post(reverse('approvals:officer_review', args=[r1.pk]), {'action':'approved','remarks':'ok'}, HTTP_HOST='localhost')
        self.assertEqual(res.status_code, 302)
        app.refresh_from_db()
        self.assertEqual(app.status, Application.Status.APPROVED)

    def test_officer_without_department_sees_no_reviews(self):
        review_app = Application.objects.create(
            applicant=self.user, industrial_unit=self.unit,
            approval_type=self.approval, status=Application.Status.UNDER_REVIEW,
        )
        review = DepartmentalReview.objects.create(
            application=review_app, department=self.dept_fire,
        )
        self.officer.profile.department = None
        self.officer.profile.save()
        self.client.force_login(self.officer)

        response = self.client.get(reverse('approvals:officer_assigned'))

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(review, response.context['reviews'])

    def test_officer_without_department_cannot_open_review(self):
        review_app = Application.objects.create(
            applicant=self.user, industrial_unit=self.unit,
            approval_type=self.approval, status=Application.Status.UNDER_REVIEW,
        )
        review = DepartmentalReview.objects.create(
            application=review_app, department=self.dept_fire,
        )
        self.officer.profile.department = None
        self.officer.profile.save()
        self.client.force_login(self.officer)

        response = self.client.get(reverse('approvals:officer_review', args=[review.pk]))

        self.assertRedirects(response, reverse('approvals:officer_assigned'))
