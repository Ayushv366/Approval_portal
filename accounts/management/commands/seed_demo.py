from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User, UserProfile
from approvals.models import Application, ApplicationHistory, ApprovalType
from departments.models import Department
from industries.models import IndustrialUnit
from workflows.models import DepartmentalReview


DEMO_USERS = [
    {
        'username': 'industrialist',
        'email': 'industrialist@demo.local',
        'first_name': 'Rahul',
        'last_name': 'Sharma',
        'role': User.Roles.INDUSTRIALIST,
        'phone': '+91-9876543210',
    },
    {
        'username': 'officer',
        'email': 'officer@demo.local',
        'first_name': 'Pooja',
        'last_name': 'Desai',
        'role': User.Roles.OFFICER,
        'phone': '+91-9876543211',
        'department_code': 'ENV',
        'employee_id': 'GOV-ENV-001',
        'designation': 'Environmental Officer',
    },
    {
        'username': 'inspector',
        'email': 'inspector@demo.local',
        'first_name': 'Amit',
        'last_name': 'Patel',
        'role': User.Roles.INSPECTOR,
        'phone': '+91-9876543212',
        'department_code': 'INSP',
        'employee_id': 'GOV-INSP-001',
        'designation': 'Field Inspector',
    },
    {
        'username': 'admin',
        'email': 'admin@demo.local',
        'first_name': 'Sonia',
        'last_name': 'Iyer',
        'role': User.Roles.ADMIN,
        'phone': '+91-9876543213',
        'employee_id': 'GOV-ADM-001',
        'designation': 'System Administrator',
    },
]

DEPARTMENTS = [
    {'name': 'Environment Department', 'code': 'ENV', 'description': 'Environmental clearances and pollution control.'},
    {'name': 'Fire and Safety Department', 'code': 'FIRE', 'description': 'Fire safety NOCs and inspections.'},
    {'name': 'Land and Planning Department', 'code': 'LAND', 'description': 'Land use permissions and building plan approvals.'},
    {'name': 'Labour Department', 'code': 'LAB', 'description': 'Labour registrations and workforce compliance.'},
    {'name': 'Inspection Wing', 'code': 'INSP', 'description': 'Field inspections and site verification.'},
]

APPROVAL_TYPES = [
    {
        'name': 'Factory Establishment License',
        'dept_code': 'LAND',
        'description': 'Permission to establish a new factory or industrial unit.',
        'eligibility_criteria': 'Registered business with valid land documents and building plan approval.',
        'required_documents': ['Land ownership/lease deed', 'Building plan approval', 'Incorporation certificate'],
        'estimated_processing_days': 30,
        'application_fee': 5000,
        'workflow_codes': ['ENV', 'FIRE', 'LAND', 'LAB'],
    },
    {
        'name': 'Pollution Control NOC',
        'dept_code': 'ENV',
        'description': 'No Objection Certificate for emissions and effluents.',
        'eligibility_criteria': 'Industries with potential air/water pollution impact.',
        'required_documents': ['Environmental impact assessment', 'Effluent treatment plan', 'Site layout'],
        'estimated_processing_days': 45,
        'application_fee': 10000,
        'workflow_codes': ['ENV', 'FIRE', 'LAND', 'LAB'],
    },
    {
        'name': 'Fire Safety NOC',
        'dept_code': 'FIRE',
        'description': 'Fire safety clearance for industrial premises.',
        'eligibility_criteria': 'All industrial units with fire risk.',
        'required_documents': ['Fire safety plan', 'Building layout with exits', 'Equipment list'],
        'estimated_processing_days': 15,
        'application_fee': 2500,
        'workflow_codes': ['FIRE'],
    },
]


class Command(BaseCommand):
    help = 'Seed demo users, departments, approval types, and sample application data.'

    @transaction.atomic
    def handle(self, *args, **options):
        self._create_groups()
        departments = self._create_departments()
        users = self._create_users(departments)
        self._create_approval_types(departments)
        self._create_sample_data(users, departments)
        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
        self.stdout.write('Demo password for all accounts: Demo@12345')

    def _create_groups(self):
        for role, _label in User.Roles.choices:
            Group.objects.get_or_create(name=role)

    def _create_departments(self):
        result = {}
        for dept in DEPARTMENTS:
            obj, _ = Department.objects.update_or_create(code=dept['code'], defaults=dept)
            result[obj.code] = obj
        self.stdout.write(f'{len(result)} departments ensured.')
        return result

    def _create_users(self, departments):
        password = 'Demo@12345'
        users = {}
        for raw in DEMO_USERS:
            data = dict(raw)
            dept_code = data.pop('department_code', None)
            employee_id = data.pop('employee_id', '')
            designation = data.pop('designation', '')
            username = data['username']
            user, created = User.objects.get_or_create(username=username, defaults=data)
            if created:
                user.set_password(password)
            user.email = data['email']
            user.first_name = data['first_name']
            user.last_name = data['last_name']
            user.role = data['role']
            user.phone = data.get('phone', '')
            user.email_verified = True
            user.is_active = True
            if user.role == User.Roles.ADMIN:
                user.is_staff = True
                user.is_superuser = True
            user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.employee_id = employee_id
            profile.designation = designation
            if dept_code and dept_code in departments:
                profile.department = departments[dept_code]
            profile.save()
            group = Group.objects.get(name=user.role)
            user.groups.add(group)
            users[username] = user
            self.stdout.write(f'{"Created" if created else "Updated"} {user.role} user: {username}')
        return users

    def _create_approval_types(self, departments):
        for raw in APPROVAL_TYPES:
            data = dict(raw)
            dept = departments[data.pop('dept_code')]
            workflow_codes = data.pop('workflow_codes', [])
            obj, _ = ApprovalType.objects.update_or_create(name=data['name'], defaults={**data, 'department': dept})
            obj.workflow_departments.set([departments[c] for c in workflow_codes if c in departments])
        self.stdout.write(f'{ApprovalType.objects.count()} approval types ensured.')

    def _create_sample_data(self, users, departments):
        from inspections.models import Inspection
        from compliance.models import ComplianceRule, ComplianceRecord
        from schemes.models import GovernmentScheme
        from grievances.models import Grievance, GrievanceMessage
        from datetime import date, timedelta

        industrialist = users.get('industrialist')
        inspector = users.get('inspector')
        if not industrialist:
            return
        unit, _ = IndustrialUnit.objects.get_or_create(
            owner=industrialist,
            name='Precision Auto Components Pvt. Ltd.',
            defaults={
                'business_type': 'Private Limited',
                'industry_category': 'Automotive',
                'registered_address': 'Plot 42, Phase II, Industrial Area',
                'state': 'Maharashtra',
                'district': 'Pune',
                'pincode': '411026',
                'investment_amount': 45000000,
                'number_of_employees': 120,
                'land_details': '2 acres, leased, MIDC industrial zone',
                'contact_person': 'Rahul Sharma',
                'contact_phone': '+91-9876543210',
                'contact_email': 'industrialist@demo.local',
                'gstin': '27AABCP1234Q1ZS',
                'pan': 'AABCP1234Q',
            }
        )
        approval_type = ApprovalType.objects.filter(name='Pollution Control NOC').first()
        if approval_type:
            app, created = Application.objects.get_or_create(
                applicant=industrialist,
                industrial_unit=unit,
                approval_type=approval_type,
                defaults={
                    'status': Application.Status.UNDER_REVIEW,
                    'form_data': {
                        'project_description': 'Expansion of paint shop with effluent treatment upgrade.',
                        'proposed_activity': 'Automotive component coating and finishing',
                        'commencement_date': '2026-12-15',
                        'additional_details': 'Includes new ETP unit and air filtration system.',
                    },
                    'submitted_at': timezone.now(),
                }
            )
            if created or not app.departmental_reviews.exists():
                app.status = Application.Status.UNDER_REVIEW
                app.submitted_at = app.submitted_at or timezone.now()
                app.save()
                for code, status, remarks in [
                    ('ENV', DepartmentalReview.Status.UNDER_REVIEW, 'EIA report under technical evaluation.'),
                    ('FIRE', DepartmentalReview.Status.APPROVED, 'Fire safety plan meets requirements.'),
                    ('LAND', DepartmentalReview.Status.PENDING, ''),
                    ('LAB', DepartmentalReview.Status.NOT_STARTED, ''),
                ]:
                    dept = departments.get(code)
                    if not dept:
                        continue
                    DepartmentalReview.objects.update_or_create(
                        application=app, department=dept,
                        defaults={'status': status, 'remarks': remarks}
                    )
                ApplicationHistory.objects.get_or_create(application=app, action='Submitted', defaults={'description': 'Sample application submitted for demo.', 'actor': industrialist})
                ApplicationHistory.objects.get_or_create(application=app, action='Department review: Approved', defaults={'description': 'Fire and Safety Department: Fire safety plan meets requirements.', 'actor': users.get('officer')})

        # Schemes
        for s in [
            {'name':'MSME Capital Investment Subsidy (Illustrative Demo)','issuing_department':'Ministry of MSME','category':'capital_investment','financial_benefits':'Up to 25% subsidy on eligible plant and machinery (illustrative).','eligibility_criteria':'Registered MSME with valid Udyam registration.','required_documents':'Udyam certificate\nInvoices\nBank statement','target_industry':'Manufacturing','target_business_size':'MSME','is_demo':True},
            {'name':'Employment Generation Incentive (Illustrative Demo)','issuing_department':'Labour Department','category':'employment_incentive','financial_benefits':'Monthly incentive per new employee for a limited period (illustrative).','eligibility_criteria':'Units employing 10+ workers with statutory registrations.','required_documents':'Employee roster\nEPF challans','target_industry':'All','target_business_size':'MSME','is_demo':True},
            {'name':'Technology Modernization Grant (Illustrative Demo)','issuing_department':'DPIIT','category':'technology_modernization','financial_benefits':'Grant support for technology upgrades (illustrative).','eligibility_criteria':'Existing industrial unit with 3+ years operation.','required_documents':'Financial statements\nUpgrade proposal','target_industry':'Manufacturing','target_business_size':'All','is_demo':True},
        ]:
            GovernmentScheme.objects.update_or_create(name=s['name'], defaults=s)

        # Compliance
        rule, _ = ComplianceRule.objects.update_or_create(title='Pollution Control NOC Renewal', defaults={'description':'Annual renewal of pollution NOC','category':'Environment','severity':'high','department':departments.get('ENV')})
        ComplianceRecord.objects.update_or_create(industrial_unit=unit, compliance_rule=rule, defaults={'due_date':date.today()+timedelta(days=30), 'expiry_date':date.today()+timedelta(days=30), 'status':'pending', 'certificate_number':'PCB-2025-001'})
        rule2, _ = ComplianceRule.objects.update_or_create(title='Fire Safety Certificate', defaults={'description':'Fire safety compliance certificate','category':'Fire Safety','severity':'medium','department':departments.get('FIRE')})
        ComplianceRecord.objects.update_or_create(industrial_unit=unit, compliance_rule=rule2, defaults={'due_date':date.today()-timedelta(days=10), 'expiry_date':date.today()-timedelta(days=10), 'status':'overdue', 'certificate_number':'FS-2024-045'})

        # Inspection
        if inspector:
            Inspection.objects.update_or_create(inspection_number='INS-00001', defaults={
                'industrial_unit': unit, 'inspector': inspector, 'scheduled_date': date.today()+timedelta(days=7),
                'status': 'scheduled', 'inspection_type': 'routine', 'checklist': [
                    {'item':'Fire extinguishers installed and accessible','compliant':True},
                    {'item':'Emergency exits clearly marked','compliant':True},
                    {'item':'Effluent treatment plant operational','compliant':False},
                ], 'remarks': 'Initial scheduled inspection.'
            })

        # Grievance
        g, _ = Grievance.objects.update_or_create(ticket_number='GRV-DEMO-0001', defaults={
            'submitted_by': industrialist, 'category': 'Application Delay', 'subject': 'Delay in pollution NOC processing',
            'description': 'My pollution control NOC application has been under review for several days. Requesting status update.',
            'assigned_department': departments.get('ENV'), 'status': 'in_progress', 'priority': 'high', 'resolution_remarks': 'Under review by department.'
        })
        if not g.messages.exists():
            GrievanceMessage.objects.create(grievance=g, sender=industrialist, message='Please provide an update on my application.')
            GrievanceMessage.objects.create(grievance=g, sender=users.get('officer'), message='Your application is currently under technical review.')

        self.stdout.write('Sample industrial unit, application, schemes, compliance, inspection, and grievance ensured.')
