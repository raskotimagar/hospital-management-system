import os
import django
import random
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone

# Setting up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hms_core.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.db import transaction
from faker import Faker

# Importing models
from core_app.models import *
from patients.models import *
from staff.models import *
from organization.models import *
from appointments.models import *
from pharmacy.models import *
from laboratory.models import *
from billing.models import *
from emr.models import *


User = get_user_model()
fake = Faker()

#names and surnames....
NEPALI_FIRST_NAMES = [
    "Nangkhana", "Dibu", "Migi", "Khim", "Parbal", "Harka", "Dema", "Buddhi", 
    "Chandra", "Tsering", "Numafung", "Sam Hang", "Sumnima", "Sangama", "Sonam", 
    "Pema", "Tashi", "Maili", "Mina", "Luffy", "Maila", "Kanchha", "Sanji", 
    "Pratima", "Zoro", "Raju", "Prami", "Jet", "Alice", "Rima", "Antikala", 
    "Monika", "Chanda", "Pirtam", "Sirish"
]

NEPALI_LAST_NAMES = [
    "Ale", "Dhimal", "Thakali", "Budha", "Chand", "Chepang", "Dumi", "Gharti", 
    "Gurung", "Ghale", "Ghotaney", "Khadka", "Lama", "Limbu", "Magar", "Maharjan", 
    "Chhantyal", "Hyolmo", "Pun", "Rai", "Rana", "Bhutia", "Subba", "Sunuwar", 
    "Sherpa", "Sampang", "Jimmi", "Tamang", "Thapa", "Tharu"
]

#Medical specialties
SPECIALIZATIONS = [
    "Cardiology", "Neurology", "Orthopedics", "Pediatrics", "Dermatology",
    "Psychiatry", "General Medicine", "Surgery", "Gynecology", "Ophthalmology",
    "ENT", "Dentistry", "Radiology", "Pathology", "Emergency Medicine"
]

# Lab tests
LAB_TESTS = [
    ("CBC", "Complete Blood Count", "Blood"),
    ("LFT", "Liver Function Test", "Blood"),
    ("RFT", "Renal Function Test", "Blood"),
    ("TSH", "Thyroid Stimulating Hormone", "Blood"),
    ("LIPID", "Lipid Profile", "Blood"),
    ("GLUC", "Glucose", "Blood"),
    ("URINAL", "Urinalysis", "Urine"),
    ("ECG", "Electrocardiogram", "N/A"),
    ("XRAY", "X-Ray Chest", "N/A"),
    ("MRI", "Magnetic Resonance Imaging", "N/A")
]


# common medications
MEDICATIONS = [
        ("Paracetamol", "Crocin", "PAN001", "Pain reliever", "tablet"),
        ("Amoxicillin", "Amoxil", "ANT001", "Antibiotic", "capsule"),
        ("Ibuprofen", "Brufen", "PAN002", "Anti-inflammatory", "tablet"),
        ("Metformin", "Glucophage", "DIA001", "Diabetes medication", "tablet"),
        ("Atorvastatin", "Lipitor", "CAR001", "Cholesterol medication", "tablet"),
        ("Omeprazole", "Losec", "GIS001", "Acid reducer", "capsule"),
        ("Salbutamol", "Ventolin", "RES001", "Asthma inhaler", "inhaler"),
        ("Cetirizine", "Zyrtec", "ALL001", "Antihistamine", "tablet")
    ]

class DummyDataGenerator:
    def __init__(self):
        self.organization = None
        self.departments = []
        self.staff_users = []
        self.patients = []
        self.medications = []
        self.lab_tests = []

    def get_random_nepali_name(self):
        return f"{random.choice(NEPALI_FIRST_NAMES)} {random.choice(NEPALI_LAST_NAMES)}"

    def create_organization(self):
        """Create main organization"""
        print("Creating organization...")
        self.organization, created = Organization.objects.get_or_create(
            name="Nepal Advanced Medical Center",
            defaults={
                'code': 'NAMC',
                'address': 'Kathmandu, Nepal',
                'phone': '+977-1-1234567',
                'email': 'info@namc.org.np',
                'timezone': 'Asia/Kathmandu'
            }
        )
        return self.organization

    def create_departments(self):
        """Create hospital departments"""
        print("Creating departments...")
        dept_names = [
            "Emergency", "Cardiology", "Neurology", "Orthopedics", 
            "Pediatrics", "Radiology", "Laboratory", "Pharmacy"
        ]
        
        for name in dept_names:
            dept, created = Department.objects.get_or_create(
                organization=self.organization,
                name=name,
                defaults={'code': name[:4].upper()}
            )
            self.departments.append(dept)

    def create_roles(self):
        """Create staff roles"""
        print("Creating roles...")
        roles_data = [
            ("Doctor", ["view_patient", "edit_patient", "prescribe_medication"]),
            ("Nurse", ["view_patient", "record_vitals"]),
            ("Pharmacist", ["dispense_medication", "view_inventory"]),
            ("Lab Technician", ["perform_tests", "view_lab_orders"]),
            ("Receptionist", ["schedule_appointments", "register_patients"]),
        ]
        
        for name, permissions in roles_data:
            Role.objects.get_or_create(name=name, defaults={'permissions': permissions})

    def create_staff_users(self):
        """Create staff users and profiles"""
        print("Creating staff users...")
        roles = list(Role.objects.all())
        
        for i in range(20):  # Creating 20 staff members
            username = f"staff_{i+1:03d}"
            email = f"{username}@namc.org.np"
            
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': random.choice(NEPALI_FIRST_NAMES),
                    'last_name': random.choice(NEPALI_LAST_NAMES),
                    'is_staff': True
                }
            )
            
            if created:
                user.set_password('password123')
                user.save()
            
            staff, created = Staff.objects.get_or_create(
                organization=self.organization,
                user=user,
                defaults={
                    'staff_code': f"EMP{i+1:03d}",
                    'department': random.choice(self.departments),
                    'title': random.choice(["Dr.", "Nurse", "Technician", "Assistant"]),
                    'is_clinical': random.choice([True, False]),
                    'work_email': email,
                    'phone': f"98{random.randint(1000000, 9999999)}"
                }
            )
            
            #Add random roles
            staff_roles = random.sample(roles, min(2, len(roles)))
            staff.roles.set(staff_roles)
            
            self.staff_users.append(staff)
            
             # Create doctor profiles for clinical staff
            if staff.is_clinical:
                Doctor.objects.get_or_create(
                    staff=staff,
                    defaults={
                        'department': staff.department,
                        'specialization': random.choice(SPECIALIZATIONS),
                        'license_number': f"MED{random.randint(10000, 99999)}",
                        'years_of_experience': random.randint(1, 30),
                        'consultation_fee': Decimal(random.uniform(500, 2000)),
                        'available_days': [1, 2, 3, 4, 5],  # Mon-Fri
                        'available_time_slots': ["09:00-12:00", "14:00-17:00"],
                        'room_number': f"R{random.randint(100, 500)}",
                        'rating': Decimal(random.uniform(3.5, 5.0))
                    }
                )

    def create_patients(self):
        """Create patient records"""
        print("Creating patients...")
        
        for i in range(50):  # Create 50 patients
            full_name = self.get_random_nepali_name()
            first_name, last_name = full_name.split(' ', 1)
            
            patient, created = Patient.objects.get_or_create(
                organization=self.organization,
                hospital_id=f"P{i+1:04d}",
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'date_of_birth': fake.date_of_birth(minimum_age=1, maximum_age=90),
                    'gender': random.choice(['M', 'F', 'O']),
                    'phone': f"98{random.randint(1000000, 9999999)}",
                    'email': f"patient{i+1}@example.com",
                    'address': fake.address(),
                    'emergency_contact': {
                        'name': self.get_random_nepali_name(),
                        'relationship': random.choice(['Spouse', 'Parent', 'Sibling', 'Child']),
                        'phone': f"98{random.randint(1000000, 9999999)}"
                    },
                    'identifiers': {
                        'national_id': f"{random.randint(1000000000, 9999999999)}",
                        'insurance_id': f"INS{random.randint(10000, 99999)}"
                    }
                }
            )
            self.patients.append(patient)

    def create_shifts_and_schedules(self):
        """Create work shifts and staff schedules"""
        print("Creating shifts and schedules...")
        
        shifts_data = [
            ("Morning", "07:00", "15:00"),
            ("Evening", "15:00", "23:00"),
            ("Night", "23:00", "07:00")
        ]
        
        shifts = []
        for name, start, end in shifts_data:
            shift, created = Shift.objects.get_or_create(
                name=name,
                organization=self.organization,
                defaults={
                    'start_time': start,
                    'end_time': end
                }
            )
            shifts.append(shift)
        
        # create schedules for next 7 days
        for i in range(7):
            date = timezone.now().date() + timedelta(days=i)
            for staff in random.sample(self.staff_users, 10):  #10 staff per day
                StaffSchedule.objects.get_or_create(
                    staff=staff,
                    shift=random.choice(shifts),
                    date=date,
                    defaults={'notes': fake.sentence()}
                )

    def create_wards_and_beds(self):
        """Create wards and beds"""
        print("Creating wards and beds...")
        
        ward_names = ["General Ward", "ICU", "Pediatric Ward", "Maternity Ward", "Private Ward"]
        
        for name in ward_names:
            ward, created = Ward.objects.get_or_create(
                organization=self.organization,
                name=name,
                defaults={
                    'floor': str(random.randint(1, 5)),
                    'notes': fake.sentence()
                }
            )
            
            # Create beds for each ward
            bed_count = random.randint(5, 20)
            for j in range(bed_count):
                Bed.objects.get_or_create(
                    ward=ward,
                    bed_number=f"{name[:2].upper()}{j+1:02d}",
                    defaults={
                        'is_available': random.choice([True, False]),
                        'metadata': {'type': random.choice(['Regular', 'ICU', 'Private'])}
                    }
                )

    def create_appointments(self):
        """Create appointments"""
        print("Creating appointments...")
        
        doctors = Staff.objects.filter(doctor_profile__isnull=False)
        statuses = ['scheduled', 'completed', 'cancelled', 'no-show']
        
        for i in range(100):  #Create 100 appointments
            patient = random.choice(self.patients)
            doctor = random.choice(doctors) if doctors else None
            
            start_time = timezone.now() + timedelta(days=random.randint(-30, 30))
            end_time = start_time + timedelta(minutes=30)
            
            Appointment.objects.create(
                organization=self.organization,
                patient=patient,
                requested_by=doctor.user if doctor else None,
                provider=doctor,
                start_datetime=start_time,
                end_datetime=end_time,
                type=random.choice(['consultation', 'followup', 'telemed']),
                status=random.choice(statuses),
                reason=fake.sentence(),
                location=random.choice(['Room 101', 'Room 202', 'Emergency', 'Telemedicine'])
            )

    def create_encounters_and_emr(self):
        """Create encounters and EMR data"""
        print("Creating encounters and EMR data...")
        
        appointments = Appointment.objects.filter(status='completed')
        vital_names = ['BP', 'Heart Rate', 'Temperature', 'SpO2', 'Respiratory Rate']
        
        for i in range(50):  # Create 50 encounters
            patient = random.choice(self.patients)
            appointment = random.choice(appointments) if appointments else None
            
            encounter = Encounter.objects.create(
                patient=patient,
                provider=appointment.provider if appointment else random.choice(self.staff_users),
                appointment=appointment,
                encounter_type=random.choice(['visit', 'emergency', 'followup']),
                started_at=timezone.now() - timedelta(days=random.randint(1, 30)),
                chief_complaint=fake.sentence(),
                diagnosis=[{
                    'code': f"ICD10-{random.randint(10, 99)}",
                    'description': fake.sentence(),
                    'certainty': random.choice(['confirmed', 'probable'])
                }],
                procedures=[{
                    'name': fake.word(),
                    'date': (timezone.now() - timedelta(days=random.randint(1, 30))).isoformat()
                }]
            )
            
            # Create vital signs
            for j in range(random.randint(2, 5)):
                vital_name = random.choice(vital_names)
                if vital_name == 'BP':
                    value = f"{random.randint(100, 140)}/{random.randint(60, 90)}"
                    units = "mmHg"
                elif vital_name == 'Heart Rate':
                    value = str(random.randint(60, 100))
                    units = "bpm"
                elif vital_name == 'Temperature':
                    value = str(round(random.uniform(36.5, 38.5), 1))
                    units = "°C"
                elif vital_name == 'SpO2':
                    value = str(random.randint(95, 100))
                    units = "%"
                else:
                    value = str(random.randint(12, 20))
                    units = "breaths/min"
                
                VitalSign.objects.create(
                    encounter=encounter,
                    name=vital_name,
                    value=value,
                    units=units,
                    recorded_at=encounter.started_at + timedelta(minutes=j*30)
                )
            
            #Create clinical notes
            if random.choice([True, False]):
                ClinicalNote.objects.create(
                    encounter=encounter,
                    author=encounter.provider,
                    title=fake.sentence(),
                    content=fake.text(),
                    signed=random.choice([True, False])
                )

    def create_pharmacy_data(self):
        """Create pharmacy-related data"""
        print("Creating pharmacy data...")
        
        # Create medications
        for name, brand, code, desc, unit in MEDICATIONS:
            med, created = Medication.objects.get_or_create(
                name=name,
                defaults={
                    'brand': brand,
                    'code': code,
                    'description': desc,
                    'unit': unit
                }
            )
            self.medications.append(med)
        
        # Create suppliers
        suppliers = []
        for i in range(3):
            supplier, created = Supplier.objects.get_or_create(
                name=fake.company(),
                defaults={'contact': {'phone': fake.phone_number(), 'email': fake.email()}}
            )
            suppliers.append(supplier)
        
        # Create inventory
        for medication in self.medications:
            InventoryItem.objects.create(
                medication=medication,
                lot_number=f"LOT{random.randint(1000, 9999)}",
                quantity=random.randint(10, 1000),
                reorder_level=random.randint(5, 50),
                expiry_date=timezone.now().date() + timedelta(days=random.randint(30, 365)),
                supplier=random.choice(suppliers)
            )
        
        # Create prescriptions
        encounters = Encounter.objects.all()
        for i in range(50):
            encounter = random.choice(encounters) if encounters else None
            
            prescription = Prescription.objects.create(
                encounter=encounter,
                prescribed_by=encounter.provider if encounter else random.choice(self.staff_users),
                patient=encounter.patient if encounter else random.choice(self.patients),
                notes=fake.sentence(),
                status=random.choice(['active', 'completed', 'cancelled'])
            )
            
            # Add prescription items
            for j in range(random.randint(1, 4)):
                PrescriptionItem.objects.create(
                    prescription=prescription,
                    medication=random.choice(self.medications),
                    dose=f"{random.randint(1, 4)} {random.choice(['mg', 'g', 'ml'])}",
                    frequency=random.choice(['Once daily', 'Twice daily', 'Three times daily']),
                    duration_days=random.randint(3, 14),
                    quantity=random.randint(10, 60)
                )


    def create_lab_data(self):
        """Create laboratory data"""
        print("Creating laboratory data...")
        
        # Create lab test catalog
        for code, name, specimen in LAB_TESTS:
            test, created = LabTestCatalog.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'specimen': specimen,
                    'method': fake.word(),
                    'price': Decimal(random.uniform(100, 5000))
                }
            )
            self.lab_tests.append(test)
        
        # Create lab orders
        patients = self.patients
        for i in range(30):
            patient = random.choice(patients)
            
            lab_order = LabOrder.objects.create(
                patient=patient,
                ordered_by=random.choice(self.staff_users),
                status=random.choice(['requested', 'collected', 'completed']),
                collected_at=timezone.now() - timedelta(days=random.randint(1, 10)) if random.choice([True, False]) else None
            )
            
            # Add lab order items
            tests = random.sample(self.lab_tests, random.randint(1, 3))
            for test in tests:
                LabOrderItem.objects.create(
                    lab_order=lab_order,
                    test=test,
                    result={
                        'value': str(round(random.uniform(1, 100), 1)),
                        'units': 'mg/dL',
                        'normal_range': '0-100 mg/dL',
                        'interpretation': random.choice(['Normal', 'High', 'Low'])
                    } if random.choice([True, False]) else {}
                )

    def create_billing_data(self):
        """Create billing and insurance data"""
        print("Creating billing data...")
        
        # Create insurance providers
        providers = []
        for i in range(3):
            provider, created = InsuranceProvider.objects.get_or_create(
                name=fake.company() + " Insurance",
                defaults={'contact': {'phone': fake.phone_number(), 'email': fake.email()}}
            )
            providers.append(provider)
        
        # Create insurance policies
        for patient in random.sample(self.patients, 20):  # 20 patients have insurance
            InsurancePolicy.objects.create(
                provider=random.choice(providers),
                policy_number=f"POL{random.randint(10000, 99999)}",
                patient=patient,
                coverage={'inpatient': True, 'outpatient': True, 'pharmacy': True, 'lab': True},
                valid_from=timezone.now().date() - timedelta(days=365),
                valid_to=timezone.now().date() + timedelta(days=365)
            )
        
        # Create invoices and payments
        for i in range(40):
            patient = random.choice(self.patients)
            total_amount = Decimal(random.uniform(500, 50000))
            
            invoice = Invoice.objects.create(
                patient=patient,
                issued_by=random.choice(self.staff_users),
                total_amount=total_amount,
                paid_amount=total_amount * Decimal(random.uniform(0, 1)),
                status=random.choice(['unpaid', 'partial', 'paid'])
            )
            
            # Add invoice items
            for j in range(random.randint(1, 5)):
                InvoiceItem.objects.create(
                    invoice=invoice,
                    description=fake.sentence(),
                    quantity=Decimal(random.uniform(1, 10)),
                    unit_price=Decimal(random.uniform(100, 5000))
                )
            
            # Create payments if applicable
            if invoice.status in ['partial', 'paid']:
                Payment.objects.create(
                    invoice=invoice,
                    amount=invoice.paid_amount,
                    method=random.choice(['cash', 'card', 'insurance', 'bank_transfer']),
                    reference=f"REF{random.randint(10000, 99999)}"
                )

    def generate_all_data(self):
        """Generate all dummy data"""
        print("Starting dummy data generation...")
        
        with transaction.atomic():
            self.create_organization()
            self.create_departments()
            self.create_roles()
            self.create_staff_users()
            self.create_patients()
            self.create_shifts_and_schedules()
            self.create_wards_and_beds()
            self.create_appointments()
            self.create_encounters_and_emr()
            self.create_pharmacy_data()
            self.create_lab_data()
            self.create_billing_data()
        
        print("Dummy data generation completed successfully!")


def main():
    """Main function to run the data generation"""
    generator = DummyDataGenerator()
    generator.generate_all_data()




if __name__ == "__main__":
    main()