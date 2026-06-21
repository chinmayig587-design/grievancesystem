from django.test import TestCase
from django.contrib.auth.models import User
from grievances.models import Department, UserProfile, Grievance, GrievanceHistory

class GrievanceSystemTests(TestCase):
    def setUp(self):
        # Set up a department
        self.department = Department.objects.create(
            name="Water Supply",
            code="WS",
            description="Water related issues"
        )
        
        # Set up a citizen user
        self.citizen_user = User.objects.create_user(
            username="test_citizen",
            password="password123",
            first_name="Test",
            last_name="Citizen"
        )
        self.citizen_profile = UserProfile.objects.create(
            user=self.citizen_user,
            role="CITIZEN",
            phone_number="1234567890"
        )
        
        # Set up an officer user
        self.officer_user = User.objects.create_user(
            username="test_officer",
            password="password123",
            first_name="Test",
            last_name="Officer"
        )
        self.officer_profile = UserProfile.objects.create(
            user=self.officer_user,
            role="OFFICER",
            department=self.department
        )

    def test_tracking_number_generation(self):
        # Create a grievance and verify unique tracking number is generated
        grievance = Grievance.objects.create(
            citizen=self.citizen_user,
            department=self.department,
            category="Water Supply",
            title="Leaking pipe",
            description="Pipe leak on main street.",
            status="PENDING",
            priority="LOW"
        )
        self.assertIsNotNone(grievance.tracking_number)
        self.assertTrue(grievance.tracking_number.startswith("SG-"))
        self.assertEqual(len(grievance.tracking_number), 16)  # SG- (3) + YYYYMMDD (8) + - (1) + XXXX (4) = 16
        self.assertEqual(Grievance.objects.filter(tracking_number=grievance.tracking_number).count(), 1)

    def test_grievance_status_flow(self):
        # Create grievance
        grievance = Grievance.objects.create(
            citizen=self.citizen_user,
            department=self.department,
            category="Water Supply",
            title="Leaking pipe",
            description="Pipe leak on main street.",
        )
        self.assertEqual(grievance.status, "PENDING")
        
        # Log action by officer
        history_item = GrievanceHistory.objects.create(
            grievance=grievance,
            action_by=self.officer_user,
            action="Status updated to Under Process",
            remarks="Investigating leak location."
        )
        grievance.status = "UNDER_PROCESS"
        grievance.save()
        
        self.assertEqual(grievance.status, "UNDER_PROCESS")
        self.assertEqual(grievance.history.count(), 1)
        self.assertEqual(grievance.history.first().action_by, self.officer_user)
