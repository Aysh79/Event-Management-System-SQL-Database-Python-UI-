/**********************************************
 EMS - Tables and Indexes (tables.sql)
 SQL Server - Snake_case Naming
 Normalized to 3NF
 Includes Primary Keys, Foreign Keys, Indexes
**********************************************/

-- 1) Create database
IF DB_ID('ems_db') IS NULL
BEGIN
    CREATE DATABASE ems_db;
    PRINT 'Database ems_db created.';
END
GO

USE ems_db;
GO

-- =====================
-- SCHEMAS
-- =====================
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'sec')
    EXEC('CREATE SCHEMA sec');
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'audit')
    EXEC('CREATE SCHEMA audit');
GO

-- =====================
-- 2) Tables
-- =====================

-- Client
CREATE TABLE client (
    client_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(100) NOT NULL,
    contact NVARCHAR(20),
    email NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Venue
CREATE TABLE venue (
    venue_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(150) NOT NULL,
    location NVARCHAR(200),
    capacity INT,
    price DECIMAL(12,2),
    is_active BIT DEFAULT 1,
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Event Type (static)
CREATE TABLE event_type (
    event_type_id INT IDENTITY(1,1) PRIMARY KEY,
    event_name NVARCHAR(100) NOT NULL UNIQUE
);
GO

-- Vendor
CREATE TABLE vendor (
    vendor_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(150) NOT NULL,
    contact NVARCHAR(50),
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Service (each service linked to vendor)
CREATE TABLE service (
    service_id INT IDENTITY(1,1) PRIMARY KEY,
    service_name NVARCHAR(100) NOT NULL,
    cost DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    vendor_id INT NOT NULL,
    created_at DATETIME DEFAULT GETDATE(),
    CONSTRAINT fk_service_vendor FOREIGN KEY (vendor_id) REFERENCES vendor(vendor_id) ON DELETE NO ACTION
);
GO

-- Employee
CREATE TABLE employee (
    employee_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(120) NOT NULL,
    role NVARCHAR(80),
    contact NVARCHAR(50),
    salary DECIMAL(12,2),
    status NVARCHAR(20) DEFAULT 'Active', -- Active / Inactive
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Booking
CREATE TABLE booking (
    booking_id INT IDENTITY(1,1) PRIMARY KEY,
    client_id INT NOT NULL,
    event_type_id INT NOT NULL,
    venue_id INT NOT NULL,
    booking_datetime DATETIME NOT NULL,
    total_cost DECIMAL(12,2) DEFAULT 0.00,
    payment_status NVARCHAR(30) DEFAULT 'Pending', -- Pending / Paid / Partial / Cancelled
    is_cancelled BIT DEFAULT 0,
    created_at DATETIME DEFAULT GETDATE(),
    CONSTRAINT fk_booking_client FOREIGN KEY (client_id) REFERENCES client(client_id) ON DELETE NO ACTION,
    CONSTRAINT fk_booking_eventtype FOREIGN KEY (event_type_id) REFERENCES event_type(event_type_id) ON DELETE NO ACTION,
    CONSTRAINT fk_booking_venue FOREIGN KEY (venue_id) REFERENCES venue(venue_id) ON DELETE NO ACTION
);
GO

-- Event Employee Assignment (M:N)
CREATE TABLE event_employee (
    event_employee_id INT IDENTITY(1,1) PRIMARY KEY,
    booking_id INT NOT NULL,
    employee_id INT NOT NULL,
    role_assigned NVARCHAR(80),
    created_at DATETIME DEFAULT GETDATE(),
    CONSTRAINT fk_eventemp_booking FOREIGN KEY (booking_id) REFERENCES booking(booking_id) ON DELETE CASCADE,
    CONSTRAINT fk_eventemp_employee FOREIGN KEY (employee_id) REFERENCES employee(employee_id) ON DELETE NO ACTION
);
GO

-- Event Service Assignment (M:N)
CREATE TABLE event_service (
    event_service_id INT IDENTITY(1,1) PRIMARY KEY,
    booking_id INT NOT NULL,
    service_id INT NOT NULL,
    quantity INT DEFAULT 1,
    total_cost DECIMAL(12,2) DEFAULT 0.00,
    created_at DATETIME DEFAULT GETDATE(),
    CONSTRAINT fk_eventservice_booking FOREIGN KEY (booking_id) REFERENCES booking(booking_id) ON DELETE CASCADE,
    CONSTRAINT fk_eventservice_service FOREIGN KEY (service_id) REFERENCES service(service_id) ON DELETE NO ACTION
);
GO

-- =====================
-- Authentication / Security Tables
-- =====================

-- Users
CREATE TABLE sec.app_user (
    user_id INT IDENTITY(1,1) PRIMARY KEY,
    username NVARCHAR(150) NOT NULL UNIQUE,
    email NVARCHAR(150) UNIQUE,
    password_hash NVARCHAR(256) NOT NULL,
    password_salt NVARCHAR(50) NOT NULL,
    status NVARCHAR(20) DEFAULT 'Active',
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Roles
CREATE TABLE sec.role (
    role_id INT IDENTITY(1,1) PRIMARY KEY,
    role_name NVARCHAR(100) NOT NULL UNIQUE,
    description NVARCHAR(300)
);
GO

-- User Role M:N
CREATE TABLE sec.user_role (
    user_role_id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    role_id INT NOT NULL,
    assigned_at DATETIME DEFAULT GETDATE(),
    CONSTRAINT fk_userrole_user FOREIGN KEY (user_id) REFERENCES sec.app_user(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_userrole_role FOREIGN KEY (role_id) REFERENCES sec.role(role_id) ON DELETE CASCADE,
    CONSTRAINT uc_user_role UNIQUE(user_id, role_id)
);
GO

-- =====================
-- Audit Table
-- =====================
CREATE TABLE audit.change_log (
    change_id INT IDENTITY(1,1) PRIMARY KEY,
    table_name NVARCHAR(150),
    pk_value NVARCHAR(400),
    operation NVARCHAR(10),
    changed_by NVARCHAR(200),
    change_summary NVARCHAR(MAX),
    changed_at DATETIME DEFAULT GETDATE()
);
GO

-- =====================
-- Indexes
-- =====================
CREATE INDEX idx_client_name ON client(name);
CREATE INDEX idx_booking_client ON booking(client_id);
CREATE INDEX idx_booking_date ON booking(booking_datetime);
CREATE INDEX idx_venue_name ON venue(name);
CREATE INDEX idx_service_name ON service(service_name);
CREATE INDEX idx_employee_role ON employee(role);
CREATE UNIQUE INDEX ux_app_user_username ON sec.app_user(username);
GO

PRINT 'tables.sql executed successfully.';

USE ems_db;
GO

/* =============================
   FIXED ROLE NAMES (NO SPACES)
============================= */
DELETE FROM sec.role;

INSERT INTO sec.role (role_name, description) VALUES
('Admin', 'Full system access'),
('Receptionist', 'Booking management access'),
('EmployeeManager', 'Employee & assignment management');


select * from sec.role


INSERT INTO sec.app_user
(username, email, password_hash, password_salt, status)
VALUES
('admin', 'admin@ems.com', 'CHANGE_ME', 'NOSALT', 'Active');

INSERT INTO sec.user_role (user_id, role_id)
SELECT u.user_id, r.role_id
FROM sec.app_user u, sec.role r
WHERE u.username = 'admin'
  AND r.role_name = 'Admin';


 SELECT 
    u.username,
    u.password_hash,
    r.role_name
FROM sec.app_user u
JOIN sec.user_role ur ON u.user_id = ur.user_id
JOIN sec.role r ON ur.role_id = r.role_id;



/* =============================
   STATIC EVENT TYPES
============================= */
INSERT INTO event_type (event_name) VALUES
('Wedding'),
('Conference'),
('Birthday'),
('Corporate Event'),
('Concert');

/* =============================
   STATIC VENUES
============================= */
INSERT INTO venue (name, location, capacity, price) VALUES
('City Banquet Hall', 'Downtown', 500, 200000),
('Green Park Lawn', 'North City', 800, 150000),
('Royal Marquee', 'Highway Road', 1000, 300000);

/* =============================
   STATIC VENDORS
============================= */
INSERT INTO vendor (name, contact) VALUES
('Elite Caterers', '0300-1111111'),
('Dream Decor', '0300-2222222'),
('Sound Masters', '0300-3333333'),
('Flash Photography', '0300-4444444');

/* =============================
   STATIC SERVICES
============================= */
INSERT INTO service (service_name, cost, vendor_id) VALUES
('Catering', 1500, 1),
('Decoration', 80000, 2),
('Sound System', 40000, 3),
('Photography', 60000, 4);


SELECT * FROM booking;
SELECT * FROM vendor;

ALTER TABLE employee
DROP COLUMN role;
DROP INDEX idx_employee_role ON employee;


select * from employee


BEGIN TRAN;

-- 1️⃣ Delete booking-related child records
DELETE FROM event_service;
DELETE FROM event_employee;

-- 2️⃣ Delete bookings
DELETE FROM booking;

-- 3️⃣ Delete clients
DELETE FROM client;

DBCC CHECKIDENT ('booking', RESEED, 0);
DBCC CHECKIDENT ('client', RESEED, 0);

COMMIT TRAN;


DELETE FROM event_service;   -- services linked to bookings
DELETE FROM event_employee;  -- employees linked to bookings
DELETE FROM booking;         -- bookings themselves

DELETE FROM service;
DELETE FROM  vendor;
DELETE FROM  event_type;   -- your "events" table

-- For vendor table
DBCC CHECKIDENT ('vendor', RESEED, 0);
-- For service table
DBCC CHECKIDENT ('service', RESEED, 0);
-- For event table
DBCC CHECKIDENT ('event_type', RESEED, 0);




