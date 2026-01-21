/**********************************************
 EMS - Views (views.sql)
 SQL Server
 Includes:
 - Booking summary view
 - Employee assignments view
 - Services per booking view
 - Revenue per event view
 - Client booking history view
**********************************************/

USE ems_db;
GO



-- =========================
-- 1) Employee Assignments View
-- =========================
IF OBJECT_ID('vw_event_assignments', 'V') IS NOT NULL DROP VIEW vw_event_assignments;
GO
CREATE VIEW vw_event_assignments AS
SELECT
    ee.event_employee_id,
    ee.booking_id,
    b.booking_datetime,
    c.name AS client_name,
    et.event_name,
    emp.employee_id,
    emp.name AS employee_name
FROM event_employee ee
JOIN booking b ON ee.booking_id = b.booking_id
JOIN client c ON b.client_id = c.client_id
JOIN event_type et ON b.event_type_id = et.event_type_id
JOIN employee emp ON ee.employee_id = emp.employee_id;
GO

-------------------------------------------------------
-------------------------------------------------------
--2) All Bookings
-------------------------------------------------------
-- Drop if exists
IF OBJECT_ID('vw_all_bookings', 'V') IS NOT NULL
    DROP VIEW vw_all_bookings;
GO

CREATE VIEW vw_all_bookings
AS
SELECT 
    b.booking_id,
    c.name AS client_name,
    e.event_name,
    b.booking_datetime,
    b.total_cost,
    b.payment_status
FROM booking b
JOIN client c ON b.client_id = c.client_id
JOIN event_type e ON b.event_type_id = e.event_type_id
GO



