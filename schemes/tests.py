from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import GovernmentScheme


class SchemeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='ind', password='Testpass123!',
            role=User.Roles.INDUSTRIALIST, email='ind@x.com')
        self.admin = User.objects.create_user(
            username='adm', password='Testpass123!',
            role=User.Roles.ADMIN, email='adm@x.com')

        self.active = GovernmentScheme.objects.create(
            name='Textile Modernisation Subsidy',
            issuing_department='Department of Textiles',
            category=GovernmentScheme.Category.SUBSIDY,
            financial_benefits='20% capital subsidy',
            eligibility_criteria='Registered textile units',
            target_industry='Textile',
            target_business_size='MSME',
        )
        self.inactive = GovernmentScheme.objects.create(
            name='Withdrawn Scheme',
            issuing_department='Department of Textiles',
            category=GovernmentScheme.Category.SUBSIDY,
            financial_benefits='n/a',
            eligibility_criteria='n/a',
            is_active=False,
        )

    def test_public_directory_is_anonymous_and_shows_active_only(self):
        res = self.client.get(reverse('schemes:public_list'))
        self.assertEqual(res.status_code, 200)
        names = list(res.context['schemes'].values_list('name', flat=True))
        self.assertIn(self.active.name, names)
        self.assertNotIn(self.inactive.name, names)

    def test_list_requires_industrialist(self):
        res = self.client.get(reverse('schemes:list'))
        self.assertEqual(res.status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('schemes:list')).status_code, 200)

    def test_search_matches_name_and_department(self):
        res = self.client.get(reverse('schemes:public_list'), {'q': 'Textile'})
        self.assertEqual(list(res.context['schemes']), [self.active])
        res = self.client.get(reverse('schemes:public_list'), {'q': 'no-such-scheme'})
        self.assertEqual(list(res.context['schemes']), [])

    def test_category_filter(self):
        res = self.client.get(reverse('schemes:public_list'), {'category': 'subsidy'})
        self.assertIn(self.active, list(res.context['schemes']))
        res = self.client.get(reverse('schemes:public_list'), {'category': 'msme_support'})
        self.assertNotIn(self.active, list(res.context['schemes']))

    def test_industry_filter_includes_unrestricted_schemes(self):
        unrestricted = GovernmentScheme.objects.create(
            name='General MSME Grant',
            issuing_department='MSME Board',
            category=GovernmentScheme.Category.MSME,
            financial_benefits='grant',
            eligibility_criteria='all',
            target_industry='All',
        )
        res = self.client.get(reverse('schemes:public_list'), {'industry': 'Textile'})
        schemes = list(res.context['schemes'])
        self.assertIn(self.active, schemes)
        self.assertIn(unrestricted, schemes)

    def test_detail_requires_login(self):
        url = reverse('schemes:detail', args=[self.active.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_inactive_scheme_detail_is_hidden(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse('schemes:detail', args=[self.inactive.pk]))
        self.assertEqual(res.status_code, 404)

    def test_admin_list_requires_admin(self):
        url = reverse('schemes:admin_list')
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_admin_can_create_scheme(self):
        self.client.force_login(self.admin)
        res = self.client.post(reverse('schemes:admin_list'), {
            'name': 'Solar Rooftop Subsidy',
            'issuing_department': 'Energy Department',
            'category': 'subsidy',
            'financial_benefits': '30%',
            'eligibility_criteria': 'All units',
        })
        self.assertEqual(res.status_code, 302)
        self.assertTrue(GovernmentScheme.objects.filter(name='Solar Rooftop Subsidy').exists())

    def test_admin_scheme_form_rejects_invalid_values(self):
        self.client.force_login(self.admin)

        response = self.client.post(reverse('schemes:admin_list'), {
            'name': 'Invalid Scheme',
            'issuing_department': 'Energy Department',
            'category': 'not-a-category',
            'financial_benefits': '30%',
            'eligibility_criteria': 'All units',
            'official_link': 'not-a-url',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Select a valid choice')
        self.assertContains(response, 'Enter a valid URL')
        self.assertFalse(GovernmentScheme.objects.filter(name='Invalid Scheme').exists())
