import os
import django

# Set up django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_grievance.settings')
django.setup()

from django.contrib.auth.models import User
from grievances.models import Department, UserProfile, Grievance, GrievanceHistory

def seed():
    print("Seeding database...")
    
    # 1. Create Departments
    departments_data = [
        {"name": "Roads & Infrastructure", "code": "RI", "description": "Responsible for maintaining public roads, highways, and street lighting."},
        {"name": "Water & Sanitation", "code": "WS", "description": "Responsible for clean drinking water supply and urban sanitation management."},
        {"name": "Electricity & Power", "code": "EP", "description": "Responsible for power generation, distribution, and transformer installations."},
        {"name": "Public Health & Hygiene", "code": "PH", "description": "Responsible for garbage collection, disease monitoring, and medical camps."},
        {"name": "Telecom & Digital Services", "code": "TC", "description": "Responsible for state fiber network, cell towers, and digital governance lines."}
    ]
    
    depts = {}
    for d_info in departments_data:
        dept, created = Department.objects.get_or_create(
            code=d_info["code"],
            defaults={"name": d_info["name"], "description": d_info["description"]}
        )
        depts[d_info["code"]] = dept
        if created:
            print(f"Created Department: {dept.name}")
            
    # 2. Create Admin Superuser
    if not User.objects.filter(username="admin").exists():
        admin_user = User.objects.create_superuser("admin", "admin@sgp.gov.in", "admin123")
        UserProfile.objects.get_or_create(user=admin_user, role="ADMIN")
        print("Created Superuser: admin / admin123")
        
    # 3. Create Officers
    officers_data = [
        {"username": "officer_water", "email": "water.officer@sgp.gov.in", "password": "officer123", "dept_code": "WS", "first_name": "Rajesh", "last_name": "Kumar"},
        {"username": "officer_power", "email": "power.officer@sgp.gov.in", "password": "officer123", "dept_code": "EP", "first_name": "Amit", "last_name": "Sharma"}
    ]
    
    for o_info in officers_data:
        if not User.objects.filter(username=o_info["username"]).exists():
            user = User.objects.create_user(
                username=o_info["username"],
                email=o_info["email"],
                password=o_info["password"],
                first_name=o_info["first_name"],
                last_name=o_info["last_name"]
            )
            UserProfile.objects.create(
                user=user,
                role="OFFICER",
                phone_number="9876543210",
                address="Sector 4, Govt Residential Blocks, New Delhi",
                department=depts[o_info["dept_code"]]
            )
            print(f"Created Officer: {user.username} ({o_info['dept_code']}) / {o_info['password']}")

    # 4. Create a Citizen
    if not User.objects.filter(username="citizen_john").exists():
        user = User.objects.create_user(
            username="citizen_john",
            email="john.doe@example.com",
            password="john123",
            first_name="John",
            last_name="Doe"
        )
        UserProfile.objects.create(
            user=user,
            role="CITIZEN",
            phone_number="9123456789",
            address="Flat 402, Sunshine Residency, Dwarka, Delhi"
        )
        print("Created Citizen: citizen_john / john123")
        
        # Create a sample grievance for John
        g1 = Grievance.objects.create(
            citizen=user,
            department=depts["WS"],
            category="Water & Sanitation",
            title="Sewer Leakage near Sunshine Gate",
            description="There has been a persistent sewer leak outside Sunshine Residency gate for the past 4 days. It is causing a foul smell and creating unhygienic conditions. Please inspect and fix.",
            status="PENDING",
            priority="MEDIUM"
        )
        GrievanceHistory.objects.create(
            grievance=g1,
            action_by=user,
            action="Grievance Submitted",
            remarks="Citizen submitted the grievance on the portal."
        )
        print(f"Created Sample Grievance: {g1.tracking_number} for citizen_john")

if __name__ == '__main__':
    seed()
