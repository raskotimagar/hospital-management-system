-- Hospital Management System PostgreSQL Schema 🧜‍♂️🧜‍♂️🧜‍♂️🧜‍♂️🧜‍♂️🧜‍♂️🧜‍♂️

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";


-- Core Organizational Tables-----------------------------------------------------

CREATE TABLE hms_organization (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50),
    address TEXT,
    phone VARCHAR(50),
    email VARCHAR(254),
    timezone VARCHAR(64) DEFAULT 'UTC',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

CREATE TABLE department (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES hms_organization(id) ON DELETE CASCADE,
    head_id UUID REFERENCES auth_user(id) ON DELETE SET NULL,
    name VARCHAR(200) NOT NULL,
    code VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    UNIQUE(organization_id, name)
);



-- Patient Management Tables-----------------------------------------------------------

CREATE TABLE patient (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES hms_organization(id) ON DELETE CASCADE,
    hospital_id VARCHAR(64) NOT NULL UNIQUE,
    first_name VARCHAR(120) NOT NULL,
    last_name VARCHAR(120) NOT NULL DEFAULT '',
    middle_name VARCHAR(120) NOT NULL DEFAULT '',
    date_of_birth DATE,
    gender CHAR(1) DEFAULT 'U' CHECK (gender IN ('M', 'F', 'O', 'U')),
    phone VARCHAR(30) NOT NULL DEFAULT '',
    email VARCHAR(254) NOT NULL DEFAULT '',
    address TEXT NOT NULL DEFAULT '',
    emergency_contact JSONB DEFAULT '{}',
    identifiers JSONB DEFAULT '{}',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

CREATE TABLE patient_identifier (
    id SERIAL PRIMARY KEY,
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    value VARCHAR(255) NOT NULL,
    UNIQUE(type, value)
);


-- Staff & HR Tables--------------------------------------------------------------------------

CREATE TABLE role (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    permissions JSONB DEFAULT '[]'
);

CREATE TABLE staff (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES hms_organization(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE UNIQUE,
    staff_code VARCHAR(64) NOT NULL UNIQUE,
    department_id UUID REFERENCES department(id) ON DELETE SET NULL,
    title VARCHAR(120) NOT NULL DEFAULT '',
    is_clinical BOOLEAN DEFAULT false,
    qualifications TEXT NOT NULL DEFAULT '',
    work_email VARCHAR(254) NOT NULL DEFAULT '',
    phone VARCHAR(30) NOT NULL DEFAULT '',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- Many-to-Many relationship between Staff and Role
CREATE TABLE staff_roles (
    id SERIAL PRIMARY KEY,
    staff_id UUID NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    role_id INTEGER NOT NULL REFERENCES role(id) ON DELETE CASCADE,
    UNIQUE(staff_id, role_id)
);

CREATE TABLE shift (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    organization_id UUID NOT NULL REFERENCES hms_organization(id) ON DELETE CASCADE
);

CREATE TABLE staff_schedule (
    id SERIAL PRIMARY KEY,
    staff_id UUID NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    shift_id INTEGER NOT NULL REFERENCES shift(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    UNIQUE(staff_id, shift_id, date)
);


-- Wards & Beds Tables------------------------------------------------------------------
CREATE TABLE ward (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES hms_organization(id) ON DELETE CASCADE,
    name VARCHAR(120) NOT NULL,
    floor VARCHAR(32) NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    UNIQUE(organization_id, name)
);

CREATE TABLE bed (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ward_id UUID NOT NULL REFERENCES ward(id) ON DELETE CASCADE,
    bed_number VARCHAR(64) NOT NULL,
    is_available BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ward_id, bed_number)
);

CREATE TABLE admission (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    admitted_by_id UUID REFERENCES staff(id) ON DELETE SET NULL,
    ward_id UUID REFERENCES ward(id) ON DELETE SET NULL,
    bed_id UUID REFERENCES bed(id) ON DELETE SET NULL,
    admitted_on TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    discharged_on TIMESTAMP WITH TIME ZONE,
    reason TEXT NOT NULL DEFAULT '',
    status VARCHAR(40) DEFAULT 'active',
    notes TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


-- Appointment System Tables-------------------------------------------------------------

CREATE TABLE appointment (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES hms_organization(id) ON DELETE CASCADE,
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    requested_by_id UUID REFERENCES auth_user(id) ON DELETE SET NULL,
    provider_id UUID REFERENCES staff(id) ON DELETE SET NULL,
    start_datetime TIMESTAMP WITH TIME ZONE NOT NULL,
    end_datetime TIMESTAMP WITH TIME ZONE NOT NULL,
    type VARCHAR(32) DEFAULT 'consultation' 
        CHECK (type IN ('consultation', 'followup', 'surgery', 'telemed')),
    status VARCHAR(32) DEFAULT 'scheduled',
    reason TEXT NOT NULL DEFAULT '',
    location VARCHAR(255) NOT NULL DEFAULT '',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


-- Electronic Medical Record (EMR) Tables------------------------------------------------------------

CREATE TABLE encounter (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    provider_id UUID REFERENCES staff(id) ON DELETE SET NULL,
    appointment_id UUID REFERENCES appointment(id) ON DELETE SET NULL,
    encounter_type VARCHAR(64) DEFAULT 'visit',
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP WITH TIME ZONE,
    chief_complaint TEXT NOT NULL DEFAULT '',
    diagnosis JSONB DEFAULT '[]',
    procedures JSONB DEFAULT '[]',
    notes TEXT NOT NULL DEFAULT '',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE vital_sign (
    id SERIAL PRIMARY KEY,
    encounter_id UUID NOT NULL REFERENCES encounter(id) ON DELETE CASCADE,
    name VARCHAR(64) NOT NULL,
    value VARCHAR(64) NOT NULL,
    units VARCHAR(32) NOT NULL DEFAULT '',
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE clinical_note (
    id SERIAL PRIMARY KEY,
    encounter_id UUID NOT NULL REFERENCES encounter(id) ON DELETE CASCADE,
    author_id UUID REFERENCES staff(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL DEFAULT '',
    content TEXT NOT NULL,
    signed BOOLEAN DEFAULT false,
    signed_at TIMESTAMP WITH TIME ZONE
);


-- Pharmacy & Medications Tables------------------------------------------------------

CREATE TABLE medication (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(255) NOT NULL DEFAULT '',
    code VARCHAR(128) NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    unit VARCHAR(32) NOT NULL DEFAULT '',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

CREATE TABLE prescription (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    encounter_id UUID NOT NULL REFERENCES encounter(id) ON DELETE CASCADE,
    prescribed_by_id UUID REFERENCES staff(id) ON DELETE SET NULL,
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    notes TEXT NOT NULL DEFAULT '',
    status VARCHAR(32) DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE prescription_item (
    id SERIAL PRIMARY KEY,
    prescription_id UUID NOT NULL REFERENCES prescription(id) ON DELETE CASCADE,
    medication_id UUID NOT NULL REFERENCES medication(id) ON DELETE RESTRICT,
    dose VARCHAR(128) NOT NULL DEFAULT '',
    frequency VARCHAR(128) NOT NULL DEFAULT '',
    duration_days INTEGER CHECK (duration_days IS NULL OR duration_days >= 1),
    quantity DECIMAL(10,2) DEFAULT 1
);

CREATE TABLE supplier (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    contact JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE inventory_item (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    medication_id UUID NOT NULL REFERENCES medication(id) ON DELETE CASCADE,
    lot_number VARCHAR(128) NOT NULL DEFAULT '',
    quantity DECIMAL(12,2) DEFAULT 0,
    reorder_level DECIMAL(12,2) DEFAULT 0,
    expiry_date DATE,
    supplier_id UUID REFERENCES supplier(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);



-- Laboratory Tables-------------------------------------------------------

CREATE TABLE lab_test_catalog (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    specimen VARCHAR(255) NOT NULL DEFAULT '',
    method VARCHAR(255) NOT NULL DEFAULT '',
    price DECIMAL(12,2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

CREATE TABLE lab_order (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    ordered_by_id UUID REFERENCES staff(id) ON DELETE SET NULL,
    status VARCHAR(64) DEFAULT 'requested',
    collected_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE lab_order_item (
    id SERIAL PRIMARY KEY,
    lab_order_id UUID NOT NULL REFERENCES lab_order(id) ON DELETE CASCADE,
    test_id UUID NOT NULL REFERENCES lab_test_catalog(id) ON DELETE CASCADE,
    result JSONB DEFAULT '{}',
    performed_at TIMESTAMP WITH TIME ZONE,
    UNIQUE(lab_order_id, test_id)
);


--Billing & Insurance Tables----------------------------------------------------------

CREATE TABLE insurance_provider (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    contact JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE insurance_policy (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    provider_id UUID NOT NULL REFERENCES insurance_provider(id) ON DELETE CASCADE,
    policy_number VARCHAR(128) NOT NULL,
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    coverage JSONB DEFAULT '{}',
    valid_from DATE,
    valid_to DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(provider_id, policy_number)
);

CREATE TABLE invoice (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient(id) ON DELETE CASCADE,
    issued_by_id UUID REFERENCES staff(id) ON DELETE SET NULL,
    total_amount DECIMAL(12,2) DEFAULT 0,
    paid_amount DECIMAL(12,2) DEFAULT 0,
    status VARCHAR(32) DEFAULT 'unpaid',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE invoice_item (
    id SERIAL PRIMARY KEY,
    invoice_id UUID NOT NULL REFERENCES invoice(id) ON DELETE CASCADE,
    description VARCHAR(512) NOT NULL,
    quantity DECIMAL(10,2) DEFAULT 1,
    unit_price DECIMAL(12,2) DEFAULT 0
);

CREATE TABLE payment (
    id SERIAL PRIMARY KEY,
    invoice_id UUID NOT NULL REFERENCES invoice(id) ON DELETE CASCADE,
    amount DECIMAL(12,2) NOT NULL,
    method VARCHAR(64) NOT NULL,
    reference VARCHAR(255) NOT NULL DEFAULT '',
    paid_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);



-- Audit & Logging Table-----------------------------------------------------------------

CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES auth_user(id) ON DELETE SET NULL,
    action VARCHAR(255) NOT NULL,
    model VARCHAR(255) NOT NULL,
    object_id VARCHAR(255) NOT NULL DEFAULT '',
    data JSONB DEFAULT '{}',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


-- Indexes for Performance--------------------------------------------------------

-- Patient indexes
CREATE INDEX idx_patient_hospital_id ON patient(hospital_id);
CREATE INDEX idx_patient_organization ON patient(organization_id);
CREATE INDEX idx_patient_name ON patient(last_name, first_name);

-- Staff indexes
CREATE INDEX idx_staff_organization ON staff(organization_id);
CREATE INDEX idx_staff_department ON staff(department_id);
CREATE INDEX idx_staff_user ON staff(user_id);

-- Appointment indexes
CREATE INDEX idx_appointment_provider_datetime ON appointment(provider_id, start_datetime);
CREATE INDEX idx_appointment_patient ON appointment(patient_id);
CREATE INDEX idx_appointment_organization ON appointment(organization_id);

-- Encounter indexes
CREATE INDEX idx_encounter_patient_datetime ON encounter(patient_id, started_at);
CREATE INDEX idx_encounter_provider ON encounter(provider_id);

-- Admission indexes
CREATE INDEX idx_admission_patient_date ON admission(patient_id, admitted_on);
CREATE INDEX idx_admission_status ON admission(status);

-- Inventory indexes
CREATE INDEX idx_inventory_medication ON inventory_item(medication_id);
CREATE INDEX idx_inventory_expiry ON inventory_item(expiry_date);

-- Lab indexes
CREATE INDEX idx_lab_order_patient ON lab_order(patient_id);
CREATE INDEX idx_lab_order_status ON lab_order(status);

-- Invoice indexes
CREATE INDEX idx_invoice_patient ON invoice(patient_id);
CREATE INDEX idx_invoice_status ON invoice(status);

-- Audit log indexes
CREATE INDEX idx_audit_log_timestamp ON audit_log(timestamp);
CREATE INDEX idx_audit_log_user ON audit_log(user_id);

-- Soft delete indexes
CREATE INDEX idx_organization_active ON hms_organization(is_active);
CREATE INDEX idx_patient_active ON patient(is_active);
CREATE INDEX idx_staff_active ON staff(is_active);
CREATE INDEX idx_ward_active ON ward(is_active);
CREATE INDEX idx_medication_active ON medication(is_active);
CREATE INDEX idx_lab_test_active ON lab_test_catalog(is_active);

-- Vital signs ordering
CREATE INDEX idx_vital_sign_recorded ON vital_sign(recorded_at DESC);




-- Comments for Documentation=====================================================

COMMENT ON TABLE hms_organization IS 'Hospital or healthcare group organization';
COMMENT ON TABLE patient IS 'Patient master data with demographic information';
COMMENT ON TABLE staff IS 'Staff members linked to user accounts';
COMMENT ON TABLE appointment IS 'Patient appointments and scheduling';
COMMENT ON TABLE encounter IS 'Clinical encounters and visits';
COMMENT ON TABLE prescription IS 'Medication prescriptions';
COMMENT ON TABLE invoice IS 'Billing invoices and payments';


-- Sample Data (Optional)==============================================================

/*
-- Insert sample organization
INSERT INTO hms_organization (id, name, code, address, phone, email) 
VALUES (uuid_generate_v4(), 'General Hospital', 'GH', '123 Main St', '+1-555-0123', 'info@generalhospital.org');

-- Insert sample department
INSERT INTO department (id, organization_id, name, code)
SELECT uuid_generate_v4(), id, 'Emergency Department', 'ED'
FROM hms_organization WHERE name = 'General Hospital';
*/