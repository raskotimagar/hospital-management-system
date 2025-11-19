#!/bin/bash

# Hospital Management System - Dummy Data Generator
# This script creates dummy data for all HMS models with Nepali context

echo "Starting Hospital Management System Dummy Data Generation..."
echo "============================================================="



# Check if Django environment is set up
if [ -z "$DJANGO_SETTINGS_MODULE" ]; then
    echo "Warning: DJANGO_SETTINGS_MODULE environment variable not set."
    echo "Make sure to run this script in your Django project context."
fi

# Nepali names data
NEPALI_FIRST_NAMES=("Nangkhana" "Dibu" "Migi" "Khim" "Parbal" "Harka" "Dema" "Buddhi" "Chandra" "Tsering" "Numafung" "Sam Hang" "Sumnima" "Sangama" "Sonam" "Pema" "Tashi" "Maili" "Mina" "Luffy" "Maila" "Kanchha" "Sanji" "Pratima" "Zoro" "Raju" "Prami" "Jet" "Alice" "Rima" "Antikala" "Monika" "Chanda" "Pirtam" "Sirish")
NEPALI_LAST_NAMES=("Ale" "Dhimal" "Thakali" "Budha" "Chand" "Chepang" "Dumi" "Gharti" "Gurung" "Ghale" "Ghotaney" "Khadka" "Lama" "Limbu" "Magar" "Maharjan" "Chhantyal" "Hyolmo" "Pun" "Rai" "Rana" "Bhutia" "Subba" "Sunuwar" "Sherpa" "Sampang" "Jimmi" "Tamang" "Thapa" "Tharu")
NEPALI_PLACES=("Kathmandu" "Pokhara" "Lalitpur" "Bharatpur" "Biratnagar" "Birgunj" "Butwal" "Dharan" "Dhangadhi" "Hetauda" "Itahari" "Janakpur" "Kirtipur" "Madhyapur Thimi" "Nepalgunj" "Tikapur")

generate_dummy_data() {
    echo "Creating Organizations..."
    python manage.py shell << EOF
import os
import random
from datetime import datetime, timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model
from faker import Faker

fake = Faker()

# Set Nepali locale for some context
fake_ne = Faker('ne_NP')

User = get_user_model()

# First, create a superuser if doesn't exist
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('raskoti', 'raskoti@hospital.com', 'Raskoti@009')
    print("Created admin user")

# Import models
from django.apps import apps

# Get all models
Organization = apps.get_model('organization', 'Organization')
Department = apps.get_model('organization', 'Department')
Patient = apps.get_model('patients', 'Patient')
Staff = apps.get_model('staff', 'Staff')
Role = apps.get_model('staff', 'Role')
Doctor = apps.get_model('staff', 'Doctor')
Shift = apps.get_model('staff', 'Shift')
StaffSchedule = apps.get_model('staff', 'StaffSchedule')
Ward = apps.get_model('organization', 'Ward')
Bed = apps.get_model('organization', 'Bed')
Admission = apps.get_model('patients', 'Admission')
Appointment = apps.get_model('appointments', 'Appointment')
Encounter = apps.get_model('emr', 'Encounter')
VitalSign = apps.get_model('emr', 'VitalSign')
ClinicalNote = apps.get_model('emr', 'ClinicalNote')
Medication = apps.get_model('pharmacy', 'Medication')
Prescription = apps.get_model('pharmacy', 'Prescription')
PrescriptionItem = apps.get_model('pharmacy', 'PrescriptionItem')
Supplier = apps.get_model('pharmacy', 'Supplier')
InventoryItem = apps.get_model('pharmacy', 'InventoryItem')
LabTestCatalog = apps.get_model('laboratory', 'LabTestCatalog')
LabOrder = apps.get_model('laboratory', 'LabOrder')
LabOrderItem = apps.get_model('laboratory', 'LabOrderItem')
InsuranceProvider = apps.get_model('billing', 'InsuranceProvider')
InsurancePolicy = apps.get_model('billing', 'InsurancePolicy')
Invoice = apps.get_model('billing', 'Invoice')
InvoiceItem = apps.get_model('billing', 'InvoiceItem')
Payment = apps.get_model('billing', 'Payment')

# Nepali names lists (from shell script)
nepali_first_names = $NEPALI_FIRST_NAMES
nepali_last_names = $NEPALI_LAST_NAMES
nepali_places = $NEPALI_PLACES

# 1. Create Organization
print("Creating Organization...")
org, created = Organization.objects.get_or_create(
    name="Grande International Hospital",
    defaults={
        'code': 'GIH',
        'address': 'Tokha Road, Kathmandu',
        'phone': '+977-1-5111111',
        'email': 'info@grandehospital.com',
        'timezone': 'Asia/Kathmandu'
    }
)
print(f"Organization: {org.name}")

# 2. Create Departments
print("\\nCreating Departments...")
departments_data = [
    ('Cardiology', 'CARD'),
    ('Emergency Medicine', 'ER'),
    ('Pediatrics', 'PED'),
    ('Orthopedics', 'ORTHO'),
    ('Neurology', 'NEURO'),
    ('General Surgery', 'SURG'),
    ('Gynecology', 'GYN'),
    ('Radiology', 'RAD'),
    ('Pharmacy', 'PHARM'),
    ('Laboratory', 'LAB')
]

departments = {}
for name, code in departments_data:
    dept, created = Department.objects.get_or_create(
        organization=org,
        name=name,
        defaults={'code': code}
    )
    departments[name] = dept
    print(f"Department: {name}")

# 3. Create Roles
print("\\nCreating Roles...")
roles_data = [
    ('Doctor', ['view_patient', 'edit_patient', 'prescribe_medication']),
    ('Nurse', ['view_patient', 'record_vitals']),
    ('Pharmacist', ['dispense_medication', 'view_inventory']),
    ('Lab Technician', ['perform_tests', 'view_lab_orders']),
    ('Receptionist', ['schedule_appointments', 'register_patients']),
    ('Admin', ['all_permissions'])
]

roles = {}
for name, perms in roles_data:
    role, created = Role.objects.get_or_create(
        name=name,
        defaults={'permissions': perms}
    )
    roles[name] = role
    print(f"Role: {name}")

# 4. Create Staff Users and Staff profiles
print("\\nCreating Staff...")
staff_members = []

for i in range(20):
    first_name = random.choice(nepali_first_names)
    last_name = random.choice(nepali_last_names)
    username = f"{first_name.lower()}.{last_name.lower()}"
    email = f"{username}@grandehospital.com"
    
    # Create user
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'first_name': first_name,
            'last_name': last_name,
            'email': email
        }
    )
    if created:
        user.set_password('password123')
        user.save()
    
    # Create staff profile
    staff_code = f"STF{1000 + i}"
    dept = random.choice(list(departments.values()))
    
    staff, created = Staff.objects.get_or_create(
        staff_code=staff_code,
        defaults={
            'organization': org,
            'user': user,
            'department': dept,
            'title': random.choice(['Senior', 'Junior', 'Head']) + ' ' + dept.name.split()[0],
            'is_clinical': random.choice([True, False]),
            'qualifications': random.choice(['MBBS', 'MD', 'BSc Nursing', 'Diploma']),
            'work_email': email,
            'phone': f"98{random.randint(1000000, 9999999)}"
        }
    )
    
    # Assign roles
    if dept.name in ['Cardiology', 'Neurology', 'Orthopedics']:
        staff.roles.add(roles['Doctor'])
    elif dept.name == 'Pharmacy':
        staff.roles.add(roles['Pharmacist'])
    elif dept.name == 'Laboratory':
        staff.roles.add(roles['Lab Technician'])
    else:
        staff.roles.add(random.choice(list(roles.values())))
    
    staff_members.append(staff)
    print(f"Staff: {staff.staff_code} - {user.get_full_name()}")

# 5. Create Doctors (subset of clinical staff)
print("\\nCreating Doctors...")
doctors = []
clinical_staff = [s for s in staff_members if s.is_clinical]

for i, staff in enumerate(clinical_staff[:8]):
    specializations = ['Cardiology', 'Neurology', 'Orthopedics', 'Pediatrics', 'General Surgery', 'Gynecology']
    doctor, created = Doctor.objects.get_or_create(
        staff=staff,
        defaults={
            'department': staff.department,
            'specialization': random.choice(specializations),
            'license_number': f"MED-{random.randint(10000, 99999)}",
            'years_of_experience': random.randint(1, 30),
            'consultation_fee': random.randint(500, 2000),
            'available_days': ['Monday', 'Wednesday', 'Friday'],
            'available_time_slots': ['09:00-12:00', '14:00-17:00'],
            'room_number': f"R{100 + i}",
            'rating': round(random.uniform(3.5, 5.0), 2)
        }
    )
    doctors.append(doctor)
    print(f"Doctor: Dr. {staff.user.get_full_name()} - {doctor.specialization}")

# 6. Create Patients
print("\\nCreating Patients...")
patients = []

for i in range(50):
    first_name = random.choice(nepali_first_names)
    last_name = random.choice(nepali_last_names)
    hospital_id = f"PAT{5000 + i}"
    
    patient, created = Patient.objects.get_or_create(
        hospital_id=hospital_id,
        defaults={
            'organization': org,
            'first_name': first_name,
            'last_name': last_name,
            'date_of_birth': fake.date_of_birth(minimum_age=1, maximum_age=90),
            'gender': random.choice(['M', 'F', 'O']),
            'phone': f"98{random.randint(1000000, 9999999)}",
            'email': f"{first_name.lower()}.{last_name.lower()}@gmail.com",
            'address': f"{random.randint(1, 1000)} {random.choice(nepali_places)}",
            'emergency_contact': {
                'name': random.choice(nepali_first_names) + ' ' + random.choice(nepali_last_names),
                'relationship': random.choice(['Father', 'Mother', 'Spouse', 'Sibling']),
                'phone': f"98{random.randint(1000000, 9999999)}"
            },
            'identifiers': {
                'citizenship_number': f"{random.randint(1, 99)}-{random.randint(1, 99)}-{random.randint(1000, 9999)}"
            }
        }
    )
    patients.append(patient)
    print(f"Patient: {hospital_id} - {first_name} {last_name}")

# 7. Create Wards and Beds
print("\\nCreating Wards and Beds...")
wards_data = [
    ('Emergency Ward', '1'),
    ('ICU', '2'),
    ('Pediatric Ward', '2'),
    ('Maternity Ward', '3'),
    ('General Ward A', '4'),
    ('General Ward B', '4')
]

wards = []
beds = []

for ward_name, floor in wards_data:
    ward, created = Ward.objects.get_or_create(
        organization=org,
        name=ward_name,
        defaults={'floor': floor}
    )
    wards.append(ward)
    
    # Create beds for this ward
    for j in range(10):
        bed, created = Bed.objects.get_or_create(
            ward=ward,
            bed_number=f"{ward_name[:3].upper()}-{j+1}",
            defaults={
                'is_available': random.choice([True, False])
            }
        )
        beds.append(bed)
    
    print(f"Ward: {ward_name} with 10 beds")

# 8. Create Appointments
print("\\nCreating Appointments...")
appointments = []

for i in range(100):
    patient = random.choice(patients)
    provider = random.choice(clinical_staff)
    start_time = timezone.now() + timedelta(days=random.randint(-30, 30), hours=random.randint(1, 8))
    
    appointment = Appointment.objects.create(
        organization=org,
        patient=patient,
        provider=provider,
        start_datetime=start_time,
        end_datetime=start_time + timedelta(minutes=30),
        type=random.choice(['consultation', 'followup', 'telemed']),
        status=random.choice(['scheduled', 'completed', 'cancelled']),
        reason=random.choice([
            'Routine checkup', 'Fever and cough', 'Back pain', 
            'Headache', 'Stomach pain', 'Follow-up visit'
        ]),
        location=random.choice(['Room 101', 'Room 202', 'Emergency', 'Telemedicine'])
    )
    appointments.append(appointment)

print(f"Created {len(appointments)} appointments")

# 9. Create Encounters
print("\\nCreating Encounters...")
encounters = []

for i in range(80):
    patient = random.choice(patients)
    provider = random.choice(clinical_staff)
    appointment = random.choice(appointments) if random.random() > 0.3 else None
    
    encounter = Encounter.objects.create(
        patient=patient,
        provider=provider,
        appointment=appointment,
        encounter_type=random.choice(['visit', 'checkup', 'emergency']),
        started_at=timezone.now() - timedelta(days=random.randint(1, 60)),
        chief_complaint=random.choice([
            'Fever for 3 days', 'Chest pain', 'Difficulty breathing',
            'Abdominal pain', 'Headache', 'Joint pain'
        ]),
        diagnosis=[{'code': 'J00', 'name': 'Common cold'}, {'code': 'R50', 'name': 'Fever'}],
        procedures=[{'name': 'Physical examination', 'date': timezone.now().isoformat()}]
    )
    encounters.append(encounter)

print(f"Created {len(encounters)} encounters")

# 10. Create Vital Signs
print("\\nCreating Vital Signs...")
vital_signs = []

vital_types = [
    ('Blood Pressure', 'mmHg'),
    ('Heart Rate', 'bpm'),
    ('Temperature', '°C'),
    ('Respiratory Rate', 'breaths/min'),
    ('Oxygen Saturation', '%')
]

for encounter in encounters:
    for vital_name, unit in vital_types:
        vital = VitalSign.objects.create(
            encounter=encounter,
            name=vital_name,
            value=random.choice(['120/80', '110/70', '130/85']) if vital_name == 'Blood Pressure' 
                  else str(random.randint(60, 100)) if vital_name == 'Heart Rate'
                  else str(round(random.uniform(36.5, 38.5), 1)) if vital_name == 'Temperature'
                  else str(random.randint(12, 20)) if vital_name == 'Respiratory Rate'
                  else str(random.randint(95, 99)),
            units=unit,
            recorded_at=encounter.started_at + timedelta(minutes=random.randint(1, 30))
        )
        vital_signs.append(vital)

print(f"Created {len(vital_signs)} vital sign records")

# 11. Create Clinical Notes
print("\\nCreating Clinical Notes...")
clinical_notes = []

for encounter in encounters:
    note = ClinicalNote.objects.create(
        encounter=encounter,
        author=encounter.provider,
        title=f"Progress Note - {encounter.started_at.strftime('%Y-%m-%d')}",
        content=f"Patient presented with {encounter.chief_complaint}. Examination findings normal. Plan: Follow up as needed.",
        signed=random.choice([True, False])
    )
    clinical_notes.append(note)

print(f"Created {len(clinical_notes)} clinical notes")

# 12. Create Medications and Pharmacy data
print("\\nCreating Pharmacy Data...")
medications_data = [
    ('Paracetamol', 'Panadol', 'PARA500', 'Pain and fever relief', 'tablet'),
    ('Amoxicillin', 'Amoxil', 'AMOX250', 'Antibiotic', 'capsule'),
    ('Ibuprofen', 'Brufen', 'IBU400', 'Anti-inflammatory', 'tablet'),
    ('Omeprazole', 'Losec', 'OME20', 'Acid reducer', 'capsule'),
    ('Salbutamol', 'Ventolin', 'SALB100', 'Asthma inhaler', 'puff')
]

medications = []
for name, brand, code, desc, unit in medications_data:
    med, created = Medication.objects.get_or_create(
        name=name,
        defaults={
            'brand': brand,
            'code': code,
            'description': desc,
            'unit': unit
        }
    )
    medications.append(med)

print(f"Created {len(medications)} medications")

# Create Suppliers
suppliers = []
for i in range(3):
    supplier, created = Supplier.objects.get_or_create(
        name=f"Pharma Supplier {i+1}",
        defaults={
            'contact': {
                'phone': f"01-4{random.randint(100000, 999999)}",
                'email': f"info@pharmasupplier{i+1}.com"
            }
        }
    )
    suppliers.append(supplier)

# Create Inventory
for med in medications:
    for supplier in suppliers:
        inventory, created = InventoryItem.objects.get_or_create(
            medication=med,
            supplier=supplier,
            defaults={
                'lot_number': f"LOT{random.randint(1000, 9999)}",
                'quantity': random.randint(100, 1000),
                'reorder_level': 50,
                'expiry_date': timezone.now() + timedelta(days=random.randint(100, 1000))
            }
        )

# Create Prescriptions
prescriptions = []
for i in range(60):
    encounter = random.choice(encounters)
    prescription = Prescription.objects.create(
        encounter=encounter,
        prescribed_by=encounter.provider,
        patient=encounter.patient,
        notes=random.choice(['Take with food', 'Before meals', 'As needed for pain']),
        status=random.choice(['active', 'completed', 'cancelled'])
    )
    prescriptions.append(prescription)
    
    # Add prescription items
    for j in range(random.randint(1, 3)):
        PrescriptionItem.objects.create(
            prescription=prescription,
            medication=random.choice(medications),
            dose=random.choice(['500mg', '250mg', '100mg']),
            frequency=random.choice(['Once daily', 'Twice daily', 'Three times daily']),
            duration_days=random.randint(3, 10),
            quantity=random.randint(10, 30)
        )

print(f"Created {len(prescriptions)} prescriptions")

# 13. Create Laboratory Data
print("\\nCreating Laboratory Data...")
lab_tests_data = [
    ('CBC', 'Complete Blood Count', 'Blood', 'Automated analyzer'),
    ('LFT', 'Liver Function Test', 'Blood', 'Spectrophotometry'),
    ('RFT', 'Renal Function Test', 'Blood', 'Spectrophotometry'),
    ('LIPID', 'Lipid Profile', 'Blood', 'Enzymatic method'),
    ('GLUC', 'Blood Glucose', 'Blood', 'Glucometer')
]

lab_tests = []
for code, name, specimen, method in lab_tests_data:
    test, created = LabTestCatalog.objects.get_or_create(
        code=code,
        defaults={
            'name': name,
            'specimen': specimen,
            'method': method,
            'price': random.randint(200, 1000)
        }
    )
    lab_tests.append(test)

# Create Lab Orders
lab_orders = []
for i in range(40):
    patient = random.choice(patients)
    order = LabOrder.objects.create(
        patient=patient,
        ordered_by=random.choice(clinical_staff),
        status=random.choice(['requested', 'collected', 'completed']),
        collected_at=timezone.now() - timedelta(days=random.randint(1, 30)) if random.random() > 0.3 else None
    )
    
    # Add test items
    for test in random.sample(lab_tests, random.randint(1, 3)):
        LabOrderItem.objects.create(
            lab_order=order,
            test=test,
            result={'value': str(random.randint(100, 200)), 'unit': 'mg/dL', 'normal_range': '120-200'},
            performed_at=order.collected_at + timedelta(hours=2) if order.collected_at else None
        )
    
    lab_orders.append(order)

print(f"Created {len(lab_orders)} lab orders")

# 14. Create Billing Data
print("\\nCreating Billing Data...")
insurance_providers = []
for i in range(3):
    provider, created = InsuranceProvider.objects.get_or_create(
        name=f"Insurance Company {i+1}",
        defaults={
            'contact': {
                'phone': f"01-4{random.randint(100000, 999999)}",
                'email': f"info@insurance{i+1}.com"
            }
        }
    )
    insurance_providers.append(provider)

# Create Insurance Policies
for i, patient in enumerate(patients[:20]):
    policy, created = InsurancePolicy.objects.get_or_create(
        provider=random.choice(insurance_providers),
        policy_number=f"POL{10000 + i}",
        defaults={
            'patient': patient,
            'coverage': {'inpatient': 80, 'outpatient': 50, 'pharmacy': 70},
            'valid_from': timezone.now() - timedelta(days=365),
            'valid_to': timezone.now() + timedelta(days=365)
        }
    )

# Create Invoices and Payments
invoices = []
for i, patient in enumerate(patients[:30]):
    invoice = Invoice.objects.create(
        patient=patient,
        issued_by=random.choice(staff_members),
        total_amount=random.randint(1000, 10000),
        paid_amount=0,
        status='unpaid'
    )
    
    # Add invoice items
    for j in range(random.randint(1, 4)):
        InvoiceItem.objects.create(
            invoice=invoice,
            description=random.choice(['Consultation Fee', 'Lab Tests', 'Medication', 'Room Charges']),
            quantity=random.randint(1, 3),
            unit_price=random.randint(500, 3000)
        )
    
    # Create payments for some invoices
    if random.random() > 0.4:
        payment_amount = min(invoice.total_amount, random.randint(500, 5000))
        Payment.objects.create(
            invoice=invoice,
            amount=payment_amount,
            method=random.choice(['cash', 'card', 'insurance']),
            reference=f"REF{random.randint(10000, 99999)}"
        )
        invoice.paid_amount = payment_amount
        invoice.status = 'partial' if payment_amount < invoice.total_amount else 'paid'
        invoice.save()
    
    invoices.append(invoice)

print(f"Created {len(invoices)} invoices")

# 15. Create Shifts and Schedules
print("\\nCreating Staff Schedules...")
shifts_data = [
    ('Morning Shift', '06:00', '14:00'),
    ('Evening Shift', '14:00', '22:00'),
    ('Night Shift', '22:00', '06:00')
]

shifts = []
for name, start, end in shifts_data:
    shift, created = Shift.objects.get_or_create(
        name=name,
        organization=org,
        defaults={
            'start_time': start,
            'end_time': end
        }
    )
    shifts.append(shift)

# Create schedules for next 7 days
for i in range(7):
    schedule_date = timezone.now().date() + timedelta(days=i)
    for staff in random.sample(staff_members, 10):  # 10 staff per day
        StaffSchedule.objects.create(
            staff=staff,
            shift=random.choice(shifts),
            date=schedule_date,
            notes=random.choice(['', 'On call', 'Emergency duty'])
        )

print("Created staff schedules for next 7 days")

# 16. Create Admissions
print("\\nCreating Admissions...")
for i in range(20):
    patient = random.choice(patients)
    available_beds = [bed for bed in beds if bed.is_available]
    if available_beds:
        bed = random.choice(available_beds)
        bed.is_available = False
        bed.save()
        
        admission = Admission.objects.create(
            patient=patient,
            admitted_by=random.choice(clinical_staff),
            ward=bed.ward,
            bed=bed,
            admitted_on=timezone.now() - timedelta(days=random.randint(1, 10)),
            discharged_on=timezone.now() - timedelta(days=random.randint(0, 5)) if random.random() > 0.6 else None,
            reason=random.choice(['Fever', 'Surgery', 'Observation', 'Emergency']),
            status='discharged' if random.random() > 0.6 else 'active'
        )

print("Created 20 admissions")

print("\\n" + "="*50)
print("DUMMY DATA GENERATION COMPLETED!")
print("="*50)
print("Summary:")
print(f"- Organizations: 1")
print(f"- Departments: {len(departments)}")
print(f"- Staff: {len(staff_members)}")
print(f"- Doctors: {len(doctors)}")
print(f"- Patients: {len(patients)}")
print(f"- Appointments: {len(appointments)}")
print(f"- Encounters: {len(encounters)}")
print(f"- Clinical Notes: {len(clinical_notes)}")
print(f"- Medications: {len(medications)}")
print(f"- Prescriptions: {len(prescriptions)}")
print(f"- Lab Orders: {len(lab_orders)}")
print(f"- Invoices: {len(invoices)}")
print(f"- Admissions: 20")

print("\\nAdmin credentials:")
print("Username: raskoti")
print("Password: Raskoti@009")

EOF
}

# Main execution
generate_dummy_data

echo ""
echo "Dummy data generation completed!"
echo "You can now access the system with:"
echo "  Username: raskoti"
echo "  Password: Raskoti@009"