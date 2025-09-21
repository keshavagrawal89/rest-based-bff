-- Database schema for BFF playground
-- Practical schema with realistic data for performance testing

-- Connect to the database (handled by docker environment)
-- CREATE DATABASE bff_db;
-- CREATE USER bff_user WITH PASSWORD 'bff_password';

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Employees table
CREATE TABLE employees (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL,
    job_title VARCHAR(200) NOT NULL,
    hire_date DATE NOT NULL,
    manager_id UUID REFERENCES employees(id),
    salary DECIMAL(10,2),
    phone VARCHAR(20),
    address TEXT,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Benefit plans table
CREATE TABLE benefit_plans (
    id SERIAL PRIMARY KEY,
    plan_name VARCHAR(100) NOT NULL,
    plan_type VARCHAR(50) NOT NULL, -- 'health', 'dental', 'vision', 'life'
    provider VARCHAR(100) NOT NULL,
    premium_monthly DECIMAL(8,2) NOT NULL,
    deductible DECIMAL(8,2),
    max_coverage DECIMAL(10,2),
    description TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Employee benefit enrollments
CREATE TABLE employee_benefits (
    id SERIAL PRIMARY KEY,
    employee_id UUID NOT NULL REFERENCES employees(id),
    plan_id INTEGER NOT NULL REFERENCES benefit_plans(id),
    enrollment_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'active', -- 'active', 'pending', 'cancelled'
    employee_contribution DECIMAL(8,2),
    employer_contribution DECIMAL(8,2),
    dependent_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(employee_id, plan_id)
);

-- Benefit claims
CREATE TABLE benefit_claims (
    id SERIAL PRIMARY KEY,
    employee_benefit_id INTEGER NOT NULL REFERENCES employee_benefits(id),
    claim_date DATE NOT NULL,
    claim_amount DECIMAL(10,2) NOT NULL,
    claim_type VARCHAR(50) NOT NULL, -- 'medical', 'dental', 'vision', 'pharmacy'
    provider_name VARCHAR(200),
    status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'approved', 'denied', 'paid'
    processed_date DATE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Employee reviews/evaluations
CREATE TABLE reviews (
    id SERIAL PRIMARY KEY,
    employee_id UUID NOT NULL REFERENCES employees(id),
    reviewer_id UUID NOT NULL REFERENCES employees(id),
    review_period VARCHAR(20) NOT NULL, -- 'Q1-2024', 'Annual-2024'
    overall_rating INTEGER,
    goals_rating INTEGER,
    comments TEXT,
    status VARCHAR(20) DEFAULT 'draft', -- 'draft', 'completed', 'approved'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Notifications
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    employee_id UUID NOT NULL REFERENCES employees(id),
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'benefits', 'hr', 'payroll', 'general'
    is_urgent BOOLEAN DEFAULT false,
    is_read BOOLEAN DEFAULT false,
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_employees_department ON employees(department);
CREATE INDEX idx_employees_manager ON employees(manager_id);
CREATE INDEX idx_employees_status ON employees(status);
CREATE INDEX idx_employees_email ON employees(email);

CREATE INDEX idx_benefit_plans_type ON benefit_plans(plan_type);
CREATE INDEX idx_benefit_plans_active ON benefit_plans(is_active);

CREATE INDEX idx_employee_benefits_employee ON employee_benefits(employee_id);
CREATE INDEX idx_employee_benefits_status ON employee_benefits(status);
CREATE INDEX idx_employee_benefits_employee_status ON employee_benefits(employee_id, status);

CREATE INDEX idx_benefit_claims_employee_benefit ON benefit_claims(employee_benefit_id);
CREATE INDEX idx_benefit_claims_date ON benefit_claims(claim_date);
CREATE INDEX idx_benefit_claims_status ON benefit_claims(status);

CREATE INDEX idx_reviews_employee ON reviews(employee_id);
CREATE INDEX idx_reviews_period ON reviews(review_period);

CREATE INDEX idx_notifications_employee ON notifications(employee_id);
CREATE INDEX idx_notifications_urgent ON notifications(is_urgent);
CREATE INDEX idx_notifications_read ON notifications(is_read);
CREATE INDEX idx_notifications_employee_read ON notifications(employee_id, is_read);

-- Insert sample data
-- Insert employees
INSERT INTO employees (employee_id, email, first_name, last_name, department, job_title, hire_date, salary, phone) VALUES
('EMP001', 'john.doe@company.com', 'John', 'Doe', 'Engineering', 'Senior Software Engineer', '2022-01-15'::date, 95000.00, '555-0101'),
('EMP002', 'jane.smith@company.com', 'Jane', 'Smith', 'Engineering', 'Engineering Manager', '2021-03-10'::date, 120000.00, '555-0102'),
('EMP003', 'mike.johnson@company.com', 'Mike', 'Johnson', 'Sales', 'Sales Director', '2020-06-01'::date, 110000.00, '555-0103'),
('EMP004', 'sarah.wilson@company.com', 'Sarah', 'Wilson', 'Marketing', 'Marketing Manager', '2022-09-12'::date, 85000.00, '555-0104'),
('EMP005', 'david.brown@company.com', 'David', 'Brown', 'HR', 'HR Specialist', '2023-01-20'::date, 75000.00, '555-0105'),
('EMP006', 'emily.davis@company.com', 'Emily', 'Davis', 'Engineering', 'Software Engineer', '2023-04-15'::date, 80000.00, '555-0106'),
('EMP007', 'robert.miller@company.com', 'Robert', 'Miller', 'Finance', 'Finance Manager', '2021-11-08'::date, 90000.00, '555-0107'),
('EMP008', 'lisa.garcia@company.com', 'Lisa', 'Garcia', 'Sales', 'Sales Representative', '2023-02-28'::date, 65000.00, '555-0108'),
('EMP009', 'michael.jones@company.com', 'Michael', 'Jones', 'Engineering', 'DevOps Engineer', '2022-08-20'::date, 88000.00, '555-0109'),
('EMP010', 'amanda.white@company.com', 'Amanda', 'White', 'Product', 'Product Manager', '2021-12-05'::date, 105000.00, '555-0110'),
('EMP011', 'chris.taylor@company.com', 'Chris', 'Taylor', 'Design', 'UX Designer', '2023-03-22'::date, 78000.00, '555-0111'),
('EMP012', 'nicole.martin@company.com', 'Nicole', 'Martin', 'Marketing', 'Content Manager', '2022-11-14'::date, 70000.00, '555-0112');

-- Set manager relationships
UPDATE employees SET manager_id = (SELECT id FROM employees WHERE employee_id = 'EMP002') WHERE employee_id IN ('EMP001', 'EMP006', 'EMP009');
UPDATE employees SET manager_id = (SELECT id FROM employees WHERE employee_id = 'EMP003') WHERE employee_id = 'EMP008';
UPDATE employees SET manager_id = (SELECT id FROM employees WHERE employee_id = 'EMP004') WHERE employee_id = 'EMP012';

-- Insert benefit plans
INSERT INTO benefit_plans (plan_name, plan_type, provider, premium_monthly, deductible, max_coverage, description) VALUES
('Premium Health Plus', 'health', 'BlueCross BlueShield', 450.00, 1000.00, 500000.00, 'Comprehensive health coverage with low deductible'),
('Basic Health Plan', 'health', 'Aetna', 280.00, 2500.00, 250000.00, 'Basic health coverage for essential care'),
('Health Savings Account', 'health', 'HSA Bank', 0.00, 3000.00, 300000.00, 'High-deductible plan with HSA'),
('Dental Complete', 'dental', 'Delta Dental', 85.00, 50.00, 5000.00, 'Full dental coverage including orthodontics'),
('Basic Dental', 'dental', 'Cigna Dental', 45.00, 100.00, 2500.00, 'Basic dental care and cleanings'),
('Vision Care', 'vision', 'VSP', 35.00, 0.00, 2000.00, 'Eye exams, glasses, and contact lenses'),
('Life Insurance', 'life', 'MetLife', 120.00, 0.00, 300000.00, 'Term life insurance coverage'),
('Disability Insurance', 'life', 'Guardian', 80.00, 0.00, 0.00, 'Short and long-term disability coverage');

-- Insert employee benefit enrollments (more realistic distribution)
-- Using SELECT to lookup UUIDs from employee_id
INSERT INTO employee_benefits (employee_id, plan_id, enrollment_date, employee_contribution, employer_contribution, dependent_count)
SELECT e.id, 1, '2022-01-15'::date::date, 180.00, 270.00, 2 FROM employees e WHERE e.employee_id = 'EMP001'
UNION ALL
SELECT e.id, 4, '2022-01-15'::date::date, 34.00, 51.00, 2 FROM employees e WHERE e.employee_id = 'EMP001'
UNION ALL
SELECT e.id, 6, '2022-01-15'::date, 14.00, 21.00, 2 FROM employees e WHERE e.employee_id = 'EMP001'
UNION ALL
SELECT e.id, 7, '2022-01-15'::date, 48.00, 72.00, 0 FROM employees e WHERE e.employee_id = 'EMP001'
UNION ALL
SELECT e.id, 1, '2021-03-10'::date, 180.00, 270.00, 1 FROM employees e WHERE e.employee_id = 'EMP002'
UNION ALL
SELECT e.id, 4, '2021-03-10'::date, 34.00, 51.00, 1 FROM employees e WHERE e.employee_id = 'EMP002'
UNION ALL
SELECT e.id, 6, '2021-03-10'::date, 14.00, 21.00, 1 FROM employees e WHERE e.employee_id = 'EMP002'
UNION ALL
SELECT e.id, 7, '2021-03-10'::date, 48.00, 72.00, 0 FROM employees e WHERE e.employee_id = 'EMP002'
UNION ALL
SELECT e.id, 8, '2021-03-10'::date, 32.00, 48.00, 0 FROM employees e WHERE e.employee_id = 'EMP002'

UNION ALL
SELECT e.id, 1, '2020-06-01'::date, 180.00, 270.00, 3 FROM employees e WHERE e.employee_id = 'EMP003'
UNION ALL
SELECT e.id, 4, '2020-06-01'::date, 34.00, 51.00, 3 FROM employees e WHERE e.employee_id = 'EMP003'
UNION ALL
SELECT e.id, 7, '2020-06-01'::date, 48.00, 72.00, 0 FROM employees e WHERE e.employee_id = 'EMP003'
UNION ALL
SELECT e.id, 2, '2022-09-12'::date, 112.00, 168.00, 0 FROM employees e WHERE e.employee_id = 'EMP004'
UNION ALL
SELECT e.id, 5, '2022-09-12'::date, 18.00, 27.00, 0 FROM employees e WHERE e.employee_id = 'EMP004'
UNION ALL
SELECT e.id, 6, '2022-09-12'::date, 14.00, 21.00, 0 FROM employees e WHERE e.employee_id = 'EMP004'
UNION ALL
SELECT e.id, 2, '2023-01-20'::date, 112.00, 168.00, 1 FROM employees e WHERE e.employee_id = 'EMP005'
UNION ALL
SELECT e.id, 5, '2023-01-20'::date, 18.00, 27.00, 1 FROM employees e WHERE e.employee_id = 'EMP005'
UNION ALL
SELECT e.id, 3, '2023-04-15'::date, 0.00, 280.00, 0 FROM employees e WHERE e.employee_id = 'EMP006'
UNION ALL
SELECT e.id, 5, '2023-04-15'::date, 18.00, 27.00, 0 FROM employees e WHERE e.employee_id = 'EMP006'
UNION ALL
SELECT e.id, 1, '2021-11-08'::date, 180.00, 270.00, 2 FROM employees e WHERE e.employee_id = 'EMP007'
UNION ALL
SELECT e.id, 4, '2021-11-08'::date, 34.00, 51.00, 2 FROM employees e WHERE e.employee_id = 'EMP007'
UNION ALL
SELECT e.id, 7, '2021-11-08'::date, 48.00, 72.00, 0 FROM employees e WHERE e.employee_id = 'EMP007'
UNION ALL
SELECT e.id, 2, '2023-02-28'::date, 112.00, 168.00, 0 FROM employees e WHERE e.employee_id = 'EMP008'
UNION ALL
SELECT e.id, 1, '2022-08-20'::date, 180.00, 270.00, 1 FROM employees e WHERE e.employee_id = 'EMP009'
UNION ALL
SELECT e.id, 4, '2022-08-20'::date, 34.00, 51.00, 1 FROM employees e WHERE e.employee_id = 'EMP009'
UNION ALL
SELECT e.id, 1, '2021-12-05'::date, 180.00, 270.00, 2 FROM employees e WHERE e.employee_id = 'EMP010'
UNION ALL
SELECT e.id, 4, '2021-12-05'::date, 34.00, 51.00, 2 FROM employees e WHERE e.employee_id = 'EMP010'
UNION ALL
SELECT e.id, 6, '2021-12-05'::date, 14.00, 21.00, 2 FROM employees e WHERE e.employee_id = 'EMP010'
UNION ALL
SELECT e.id, 2, '2023-03-22'::date, 112.00, 168.00, 0 FROM employees e WHERE e.employee_id = 'EMP011'
UNION ALL
SELECT e.id, 6, '2023-03-22'::date, 14.00, 21.00, 0 FROM employees e WHERE e.employee_id = 'EMP011'
UNION ALL
SELECT e.id, 2, '2022-11-14'::date, 112.00, 168.00, 1 FROM employees e WHERE e.employee_id = 'EMP012'
UNION ALL
SELECT e.id, 5, '2022-11-14'::date, 18.00, 27.00, 1 FROM employees e WHERE e.employee_id = 'EMP012';

-- Insert realistic benefit claims
INSERT INTO benefit_claims (employee_benefit_id, claim_date, claim_amount, claim_type, provider_name, status, description) VALUES
(1, '2024-01-15'::date, 250.00, 'medical', 'City Medical Center', 'paid', 'Annual physical exam'),
(1, '2024-02-10'::date, 150.00, 'pharmacy', 'CVS Pharmacy', 'paid', 'Prescription medications'),
(1, '2024-02-20'::date, 85.00, 'medical', 'Urgent Care Plus', 'approved', 'Urgent care visit'),
(2, '2024-01-20'::date, 180.00, 'dental', 'Smile Dental Group', 'paid', 'Routine cleaning and checkup'),
(2, '2024-02-15'::date, 320.00, 'dental', 'Smile Dental Group', 'approved', 'Cavity filling'),
(7, '2024-01-25'::date, 1200.00, 'medical', 'Emergency Hospital', 'pending', 'Emergency room visit'),
(7, '2024-02-05'::date, 450.00, 'medical', 'Specialist Clinic', 'approved', 'Specialist consultation'),
(11, '2024-02-12'::date, 120.00, 'vision', 'Vision Center Plus', 'paid', 'Eye exam and glasses'),
(15, '2024-01-30'::date, 95.00, 'medical', 'Walk-in Clinic', 'paid', 'Minor injury treatment'),
(19, '2024-02-18'::date, 275.00, 'dental', 'Family Dentistry', 'pending', 'Dental cleaning and x-rays');

-- Insert employee reviews with variety
INSERT INTO reviews (employee_id, reviewer_id, review_period, overall_rating, goals_rating, comments, status) VALUES
('EMP001', 'EMP002', 'Annual-2023', 4.2, true, 'Strong technical skills, excellent problem solving, mentors junior developers well', 'Communication with stakeholders, documentation', '2024-12-01'::date, 'approved'),
('EMP006', 'EMP002', 'Q4-2023', 3.8, true, 'Quick learner, good coding practices, adapts well to feedback', 'Code review feedback incorporation, testing practices', '2024-04-01'::date, 'approved'),
('EMP009', 'EMP002', 'Q1-2024', 4.5, true, 'Excellent DevOps skills, improved deployment reliability by 40%', 'Cross-team collaboration', '2024-07-01'::date, 'approved'),
('EMP008', 'EMP003', 'Q1-2024', 4.0, true, 'Excellent client relationships, exceeded sales quota by 15%', 'Product knowledge depth, CRM usage', '2024-07-01'::date, 'approved'),
('EMP012', 'EMP004', 'Q4-2023', 3.5, false, 'Creative content creation, good social media engagement', 'Meeting deadlines, project planning', '2024-04-01'::date, 'approved'),
('EMP011', 'EMP010', 'Q1-2024', 4.1, true, 'Great design sense, user-focused approach, collaborative', 'Design system consistency', '2024-07-01'::date, 'completed'),
('EMP004', 'EMP002', 'Annual-2023', 3.9, true, 'Strong marketing campaigns, good ROI on ad spend', 'Data analysis skills, A/B testing', '2024-12-01'::date, 'approved');

-- Insert realistic notifications
INSERT INTO notifications (employee_id, title, message, type, is_urgent, is_read, expires_at) VALUES
('EMP001', 'Benefits Enrollment Reminder', 'Open enrollment period ends in 7 days. Please review your benefit selections.', 'benefits', true, false, '2024-03-31 23:59:59'),
('EMP001', 'Performance Review Scheduled', 'Your annual performance review is scheduled for next week.', 'hr', false, false, '2024-04-15 23:59:59'),
('EMP001', 'Claim Approved', 'Your recent medical claim for $150 has been approved and processed.', 'benefits', false, true, '2024-04-01 23:59:59'),

('EMP002', 'Team Meeting Tomorrow', 'Engineering team meeting tomorrow at 10 AM in Conference Room B.', 'general', false, true, '2024-03-15 23:59:59'),
('EMP002', 'Budget Review Due', 'Q2 budget review for your team is due by Friday.', 'general', false, false, '2024-03-22 23:59:59'),

('EMP003', 'Sales Target Update', 'Congratulations! You have exceeded your Q1 sales target by 15%.', 'general', false, false, '2024-04-01 23:59:59'),
('EMP003', 'Expense Report Due', 'Your monthly expense report is due by end of week.', 'general', false, false, '2024-03-20 23:59:59'),

('EMP004', 'Campaign Launch', 'The spring marketing campaign launches next Monday. All materials are ready.', 'general', false, true, '2024-03-18 23:59:59'),
('EMP004', 'Health Insurance Claim Update', 'Your recent claim has been approved and payment is being processed.', 'benefits', false, false, '2024-04-01 23:59:59'),

('EMP005', 'New Employee Orientation', 'Welcome! Please attend new employee orientation on Monday.', 'hr', true, false, '2024-03-18 23:59:59'),
('EMP005', 'HR Policy Update', 'Updated remote work policy is now available in the employee handbook.', 'hr', false, false, '2024-04-30 23:59:59'),

('EMP006', 'Code Review Assignment', 'You have been assigned to review PR #123 for the authentication module.', 'general', false, true, '2024-03-16 23:59:59'),
('EMP006', 'Training Opportunity', 'Advanced React training session available next month. Sign up by Friday.', 'general', false, false, '2024-03-29 23:59:59'),

('EMP007', 'Budget Planning Meeting', 'Q2 budget planning meeting scheduled for next Friday.', 'general', false, false, '2024-03-22 23:59:59'),

('EMP008', 'Sales Training Webinar', 'Mandatory sales training webinar this Thursday at 2 PM.', 'general', false, false, '2024-03-21 23:59:59'),

('EMP009', 'System Maintenance Window', 'Scheduled maintenance window this Saturday 2-4 AM. Please be on standby.', 'general', true, false, '2024-03-16 23:59:59'),
('EMP009', 'Security Audit Complete', 'Q1 security audit completed. All systems passed compliance checks.', 'general', false, true, '2024-03-20 23:59:59'),

('EMP010', 'Product Roadmap Review', 'Q2 product roadmap review meeting scheduled for Monday.', 'general', false, false, '2024-03-18 23:59:59'),

('EMP011', 'Design System Update', 'New design system components are now available in Figma.', 'general', false, false, '2024-03-25 23:59:59'),

('EMP012', 'Content Calendar Due', 'Q2 content calendar is due for review by end of week.', 'general', false, false, '2024-03-22 23:59:59');

-- Database setup complete
-- Tables, indexes, and seed data ready for BFF microservices