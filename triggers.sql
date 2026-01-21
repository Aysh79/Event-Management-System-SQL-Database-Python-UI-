/**********************************************
 EMS - Triggers (triggers.sql)
 SQL Server
 Includes:
 - Double-booking prevention
 - Auto-calculate event_service.total_cost
 - Audit logging triggers
**********************************************/

USE ems_db;
GO

-- =========================
-- 1) Prevent Double Booking Trigger
-- =========================
IF OBJECT_ID('trg_prevent_double_booking', 'TR') IS NOT NULL
    DROP TRIGGER trg_prevent_double_booking;
GO
CREATE TRIGGER trg_prevent_double_booking
ON booking
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted i
        JOIN booking b
          ON b.venue_id = i.venue_id
         AND b.booking_datetime = i.booking_datetime
         AND b.is_cancelled = 0
    )
    BEGIN
        RAISERROR ('Double booking detected for the same venue at the same date/time.', 16, 1);
        RETURN;
    END;

    INSERT INTO booking (
        client_id, event_type_id, venue_id,
        booking_datetime, total_cost,
        payment_status, is_cancelled, created_at
    )
    SELECT
        client_id, event_type_id, venue_id,
        booking_datetime, total_cost,
        payment_status, is_cancelled, GETDATE()
    FROM inserted;
END;
GO


-- =========================
-- 2) Auto-calculate Event Service Total
-- =========================
IF OBJECT_ID('trg_calc_eventservice_total', 'TR') IS NOT NULL
    DROP TRIGGER trg_calc_eventservice_total;
GO

CREATE TRIGGER trg_calc_eventservice_total
ON event_service
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE es
    SET es.total_cost = s.cost * es.quantity
    FROM event_service es
    JOIN service s ON es.service_id = s.service_id
    JOIN inserted i ON es.event_service_id = i.event_service_id;
END
GO

-- =========================
-- 3) Audit Logging Trigger Example
-- (Generic: logs INSERT/UPDATE/DELETE for key tables)
-- =========================
IF OBJECT_ID('trg_audit_booking', 'TR') IS NOT NULL
    DROP TRIGGER trg_audit_booking;
GO

CREATE TRIGGER trg_audit_booking
ON booking
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    -- Log Inserts
    INSERT INTO audit.change_log (table_name, pk_value, operation, changed_by, change_summary)
    SELECT 'booking', CAST(i.booking_id AS NVARCHAR(400)), 'INSERT', SYSTEM_USER, 'Booking added'
    FROM inserted i
    WHERE NOT EXISTS (SELECT 1 FROM deleted d WHERE d.booking_id = i.booking_id);

    -- Log Updates
    INSERT INTO audit.change_log (table_name, pk_value, operation, changed_by, change_summary)
    SELECT 'booking', CAST(i.booking_id AS NVARCHAR(400)), 'UPDATE', SYSTEM_USER, 'Booking updated'
    FROM inserted i
    JOIN deleted d ON i.booking_id = d.booking_id
    WHERE EXISTS (SELECT 1 FROM deleted d2 WHERE d2.booking_id = i.booking_id);

    -- Log Deletes
    INSERT INTO audit.change_log (table_name, pk_value, operation, changed_by, change_summary)
    SELECT 'booking', CAST(d.booking_id AS NVARCHAR(400)), 'DELETE', SYSTEM_USER, 'Booking deleted'
    FROM deleted d;
END
GO


DELETE FROM sec.user_role;
DELETE FROM sec.app_user;
DELETE FROM sec.role;


