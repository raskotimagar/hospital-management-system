# Hospital Management System (HMS)

![Django](https://img.shields.io/badge/Django-5.2-green.svg)
![DRF](https://img.shields.io/badge/Django%20REST%20Framework-3.16-blue.svg)
![PostgreSQL](https://img.shields.io/badge/SQLite-default-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)


An advanced, modular, enterprise‑level **Hospital Management System** built using **Django + Django REST Framework**.
This HMS project is designed to be scalable, maintainable, and production‑ready, with clean app separation, DRF viewsets/routers, and a well‑structured API suitable for real hospitals, clinics, and EMR platforms..

## System Overview

The HMS is designed to streamline hospital operations, improve patient care, and enhance operational efficiency through a centralized digital platform.

### Key Capabilities
- **Patient Lifecycle Management** - Registration to discharge
- **Clinical Workflows** - EMR, prescriptions, lab orders
- **Administrative Functions** - Staff management, scheduling, billing
- **Inventory & Pharmacy** - Medication management, inventory control
- **Multi-Organization Support** - Hospital groups/clinics

### Technologies Used

- **Python 3**
- **Django** (Backend Framework)
- **Django** REST Framework (API Layer)
- **SQLite** (Use PostgreSQL for production/advanced features)
- **JWT Authentication** (Recommended for frontend & mobile clients)

---


## System Architecture & Design

### **1. Modular App Architecture**

Each domain of the hospital is separated into its own Django app:
```
hms/
├── core_app/               # Shared models and utilities
│   ├── models.py           # Base models (UUID, TimeStamped, SoftDelete)
│   └── permissions.py      # Custom permissions
├── patients/               # Patient management app
├── staff/                  # Staff and HR management
├── appointments/           # Appointment scheduling
├── emr/                    # Electronic Medical Records
├── pharmacy/               # Medication and inventory
├── laboratory/             # Lab tests and orders
├── billing/                # Invoicing and payments
├── inventory/              # Inventory management
└── hms_core/               # Django settings
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

Each app contains:

* `models.py` – database models
* `serializers.py` – DRF serializers
* `views.py` - ViewSets or API views
* `urls.py` – App-specific routers
* `tests.py` – Unit and integration tests


---
## 2. Database Design & Schema
### Minimal HMS DB Schema - Core Architecture
![picture alt](hms_db_schema.png)

### Key Notes on Design:
* Models use UUIDs for primary keys for security and global uniqueness.
* Shared base models (TimeStampedModel, SoftDeleteModel) standardize timestamps and soft-deletion.
* Foreign keys and related_name carefully chosen to optimize reverse lookups (e.g., Encounter.notes).
* Each module is independent but interconnected via relations for workflows.


### Key Data Flows

* **Patient Journey**: Patient → Appointment → Encounter → Treatment
* **Clinical Workflow**: Encounter → Diagnosis → Prescription/Lab → Billing
* **Inpatient Flow**: Patient → Admission → Ward/Bed → Care → Discharge
* **Financial Flow**: Services → Invoice → Insurance → Payment
---


## 3. API Structure

All APIs follow REST standards using `ModelViewSet`s.

Example endpoints:

| Resource       | Endpoint                           |
|----------------|------------------------------------|
| Organizations  | /api/organization/organizations/   |
| Patients       | /api/patients/patients/            |
| Staff          | /api/staff/staff/                  |
| Appointments   | /api/appointments/appointments/    |
| Encounters     | /api/emr/encounters/               |
| Prescriptions  | /api/pharmacy/prescriptions/       |
| Invoices       | /api/billing/invoices/             |
| Authentication | /api/auth/                         |
| Admin Panel    | /admin/                            |
| API Root       | /api/                              |


Router Organization:
- Each app has its own urls.py for maintainability.
- Nested relationships use DRF routers for clean, predictable endpoint structures.

---

## Installation


### **1. Clone the repository**

```
git clone <https://github.com/raskotimagar/hospital-management-system.git>
cd hospital_management_system
```

### **2. Create and activate a virtual environment**

```
python -m venv venv
source venv/bin/activate
```

### **3. Install dependencies**

```
pip install -r requirements.txt
```

### **4. Apply migrations**

```
python manage.py migrate
```

### **5. Create dummy data(optional)**

```
python generate_dummy_data.py
# OR run the shell script
./create_dummy_data.sh
```
```
Also create a superuser(optional but recommended for login)
```

### **6. Run the server**

```
python manage.py runserver
```

---

## Security & Permissions
### 1. Role-Based Access Control

| Role            | Permissions                               |
|-----------------|-------------------------------------------|
| System Admin    | Full system access                        |
| Hospital Admin  | Organization management                   |
| Doctor          | Patient records, prescriptions, appointments |
| Nurse           | Patient vitals, clinical notes            |
| Pharmacist      | Medication dispensing, inventory          |
| Lab Technician  | Test orders, results                      |
| Receptionist    | Patient registration, appointments        |
| Billing Staff   | Invoices, payments                        |


### 2. Permission Classes
Custom permission examples
* IsOrganizationMember        # Access to org data only
* IsClinicalStaff            # Doctors, nurses
* CanAccessPatientData       # HIPAA-compliant data access
* IsOwnerOrReadOnly          # User-specific data

---


## Future Improvements

* Role-based permissions
* Activity logs
* Appointment reminders
* HL7/FHIR support
* Real-time dashboards

---

## Contributing
* Pull requests welcome
* Maintain modular app structure
* Follow Django & DRF best practices


---

## License

This project is open-source. Use freely for learning or real hospital projects.

---


