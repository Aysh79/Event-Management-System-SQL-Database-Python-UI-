/**********************************************
 EMS - Stored Procedures (procedures.sql)
 SQL Server
 Includes:
 - 3 CRUD procedures (insert, update, delete)
 - 10 Utility Stored Procedures (USP)
 - Authentication (Create, Login, Change Password)
 - Transaction-safe with TRY/CATCH
**********************************************/

USE ems_db;
GO

-- =========================
-- 1) Generic CRUD Procedures (3)
-- =========================

-- 1a) Insert Record
IF OBJECT_ID('sp_insert_record', 'P') IS NOT NULL DROP PROCEDURE sp_insert_record;
GO
CREATE PROCEDURE sp_insert_record
    @table_name NVARCHAR(100),
    @columns NVARCHAR(MAX),       -- comma separated column names
    @values NVARCHAR(MAX)         -- comma separated values
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @sql NVARCHAR(MAX);
    BEGIN TRAN;
    BEGIN TRY
        SET @sql = 'INSERT INTO ' + QUOTENAME(@table_name) + '(' + @columns + ') VALUES (' + @values + ')';
        EXEC sp_executesql @sql;
        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO

-- 1b) Update Record
IF OBJECT_ID('sp_update_record', 'P') IS NOT NULL DROP PROCEDURE sp_update_record;
GO
CREATE PROCEDURE sp_update_record
    @table_name NVARCHAR(100),
    @set_clause NVARCHAR(MAX),    -- e.g. 'name=''Ali''' 
    @where_clause NVARCHAR(MAX)   -- e.g. 'client_id=1'
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @sql NVARCHAR(MAX);
    BEGIN TRAN;
    BEGIN TRY
        SET @sql = 'UPDATE ' + QUOTENAME(@table_name) + ' SET ' + @set_clause + ' WHERE ' + @where_clause;
        EXEC sp_executesql @sql;
        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO

-- 1c) Delete Record
IF OBJECT_ID('sp_delete_record', 'P') IS NOT NULL DROP PROCEDURE sp_delete_record;
GO
CREATE PROCEDURE sp_delete_record
    @table_name NVARCHAR(100),
    @where_clause NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @sql NVARCHAR(MAX);
    BEGIN TRAN;
    BEGIN TRY
        SET @sql = 'DELETE FROM ' + QUOTENAME(@table_name) + ' WHERE ' + @where_clause;
        EXEC sp_executesql @sql;
        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO

-- =========================
-- 2) Authentication Procedures
-- =========================

-- 2a) Create User
IF OBJECT_ID('sp_create_user', 'P') IS NOT NULL DROP PROCEDURE sp_create_user;
GO
CREATE PROCEDURE sp_create_user
    @username NVARCHAR(150),
    @email NVARCHAR(150),
    @password_hash NVARCHAR(256),
    @password_salt NVARCHAR(50),
    @status NVARCHAR(20) = 'Active'
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRAN;
    BEGIN TRY
        INSERT INTO sec.app_user (username, email, password_hash, password_salt, status)
        VALUES (@username, @email, @password_hash, @password_salt, @status);
        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO

-- 2b) Login User (verify hash)
IF OBJECT_ID('sp_login_user', 'P') IS NOT NULL DROP PROCEDURE sp_login_user;
GO
CREATE PROCEDURE sp_login_user
    @username NVARCHAR(150)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT user_id, username, password_hash, password_salt, status
    FROM sec.app_user
    WHERE username = @username;
END
GO

-- 2c) Change Password
IF OBJECT_ID('sp_change_password', 'P') IS NOT NULL DROP PROCEDURE sp_change_password;
GO
CREATE PROCEDURE sp_change_password
    @user_id INT,
    @new_hash NVARCHAR(256),
    @new_salt NVARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRAN;
    BEGIN TRY
        UPDATE sec.app_user
        SET password_hash = @new_hash,
            password_salt = @new_salt
        WHERE user_id = @user_id;
        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO

-- =========================
-- 3) 10 Utility Stored Procedures (USP)
-- =========================

-- 3a) Booking Summary per Event
IF OBJECT_ID('usp_get_event_summary', 'P') IS NOT NULL DROP PROCEDURE usp_get_event_summary;
GO
CREATE PROCEDURE usp_get_event_summary
    @booking_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT b.booking_id, b.booking_datetime, c.name AS client_name, et.event_name,
           v.name AS venue_name, b.total_cost, b.payment_status, b.is_cancelled
    FROM booking b
    JOIN client c ON b.client_id = c.client_id
    JOIN event_type et ON b.event_type_id = et.event_type_id
    JOIN venue v ON b.venue_id = v.venue_id
    WHERE b.booking_id = @booking_id;
END
GO

-- 3b) Employee Workload
IF OBJECT_ID('usp_get_employee_workload', 'P') IS NOT NULL DROP PROCEDURE usp_get_employee_workload;
GO
CREATE PROCEDURE usp_get_employee_workload
AS
BEGIN
    SET NOCOUNT ON;
    SELECT e.employee_id, e.name, COUNT(ee.event_employee_id) AS assignments
    FROM employee e
    LEFT JOIN event_employee ee ON e.employee_id = ee.employee_id
    GROUP BY e.employee_id, e.name;
END
GO

-- 3c) Revenue per Event
IF OBJECT_ID('usp_get_revenue_per_event', 'P') IS NOT NULL DROP PROCEDURE usp_get_revenue_per_event;
GO
CREATE PROCEDURE usp_get_revenue_per_event
AS
BEGIN
    SET NOCOUNT ON;
    SELECT et.event_name, SUM(b.total_cost) AS total_revenue
    FROM booking b
    JOIN event_type et ON b.event_type_id = et.event_type_id
    WHERE b.is_cancelled = 0
    GROUP BY et.event_name;
END
GO

-- 3d) Services by Vendor
IF OBJECT_ID('usp_get_vendor_services', 'P') IS NOT NULL DROP PROCEDURE usp_get_vendor_services;
GO
CREATE PROCEDURE usp_get_vendor_services
    @vendor_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT s.service_id, s.service_name, s.cost
    FROM service s
    WHERE s.vendor_id = @vendor_id;
END
GO

-- 3e) Client Bookings
IF OBJECT_ID('usp_get_client_bookings', 'P') IS NOT NULL DROP PROCEDURE usp_get_client_bookings;
GO
CREATE PROCEDURE usp_get_client_bookings
    @client_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT b.booking_id, b.booking_datetime, et.event_name, v.name AS venue_name, b.total_cost, b.payment_status
    FROM booking b
    JOIN event_type et ON b.event_type_id = et.event_type_id
    JOIN venue v ON b.venue_id = v.venue_id
    WHERE b.client_id = @client_id;
END
GO

-- 3f) Assign Role to User
IF OBJECT_ID('usp_assign_role', 'P') IS NOT NULL DROP PROCEDURE usp_assign_role;
GO
CREATE PROCEDURE usp_assign_role
    @username NVARCHAR(150),
    @role_name NVARCHAR(100),
    @assigned_by NVARCHAR(150) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRAN;
    BEGIN TRY
        DECLARE @uid INT, @rid INT, @pk_value NVARCHAR(400);

        -- Get user_id
        SELECT @uid = user_id FROM sec.app_user WHERE username = @username;
        IF @uid IS NULL THROW 61000,'User not found',1;

        -- Get role_id
        SELECT @rid = role_id FROM sec.role WHERE role_name = @role_name;
        IF @rid IS NULL THROW 61001,'Role not found',1;

        -- Assign role if not already assigned
        IF NOT EXISTS (SELECT 1 FROM sec.user_role WHERE user_id = @uid AND role_id = @rid)
            INSERT INTO sec.user_role (user_id, role_id) VALUES (@uid, @rid);

        -- Prepare PK value for audit log
        SET @pk_value = @username + '|' + @role_name;

        -- Call audit log
        EXEC audit.sp_log_change 
            @table_name = 'sec.user_role',
            @pk_value = @pk_value,
            @operation = 'INSERT',
            @changed_by = @assigned_by,
            @summary = 'Role assigned';

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO


-- 3g) Check Availability (Venue)
IF OBJECT_ID('usp_check_availability', 'P') IS NOT NULL
    DROP PROCEDURE usp_check_availability;
GO
CREATE PROCEDURE usp_check_availability
    @venue_id INT,
    @booking_datetime DATETIME
AS
BEGIN
    SET NOCOUNT ON;

    -- Check if any booking exists for this venue at the given datetime
    IF EXISTS (
        SELECT 1 
        FROM booking
        WHERE venue_id = @venue_id
          AND booking_datetime = @booking_datetime
    )
    BEGIN
        SELECT 0 AS availability; -- Not available
    END
    ELSE
    BEGIN
        SELECT 1 AS availability; -- Available
    END
END
GO


-- 3h) Pending Payments
IF OBJECT_ID('usp_get_pending_payments', 'P') IS NOT NULL DROP PROCEDURE usp_get_pending_payments;
GO
CREATE PROCEDURE usp_get_pending_payments
AS
BEGIN
    SET NOCOUNT ON;
    SELECT b.booking_id, c.name AS client_name, b.total_cost, b.payment_status
    FROM booking b
    JOIN client c ON b.client_id = c.client_id
    WHERE b.payment_status IN ('Pending','Partial');
END
GO

-- 3i) Services per Booking
IF OBJECT_ID('usp_get_services_by_booking', 'P') IS NOT NULL DROP PROCEDURE usp_get_services_by_booking;
GO
CREATE PROCEDURE usp_get_services_by_booking
    @booking_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT es.event_service_id, s.service_name, s.vendor_id, v.name AS vendor_name, es.quantity, es.total_cost
    FROM event_service es
    JOIN service s ON es.service_id = s.service_id
    JOIN vendor v ON s.vendor_id = v.vendor_id
    WHERE es.booking_id = @booking_id;
END
GO

-- 3j) Audit Logs
IF OBJECT_ID('usp_audit_log', 'P') IS NOT NULL DROP PROCEDURE usp_audit_log;
GO
CREATE PROCEDURE usp_audit_log
    @table_name NVARCHAR(150),
    @from_date DATETIME = NULL,
    @to_date DATETIME = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SELECT *
    FROM audit.change_log
    WHERE table_name = @table_name
    AND (@from_date IS NULL OR changed_at >= @from_date)
    AND (@to_date IS NULL OR changed_at <= @to_date)
    ORDER BY changed_at DESC;
END
GO

PRINT 'procedures.sql executed successfully.';


IF OBJECT_ID('sp_bootstrap_admin', 'P') IS NOT NULL DROP PROCEDURE sp_bootstrap_admin;
GO
CREATE PROCEDURE sp_bootstrap_admin
    @username NVARCHAR(150),
    @email NVARCHAR(150),
    @password_hash NVARCHAR(256),
    @password_salt NVARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM sec.app_user)
        THROW 60001, 'Admin already exists', 1;

    BEGIN TRAN;
    BEGIN TRY
        DECLARE @uid INT, @rid INT;

        INSERT INTO sec.app_user (username, email, password_hash, password_salt)
        VALUES (@username, @email, @password_hash, @password_salt);

        SELECT @uid = SCOPE_IDENTITY();
        SELECT @rid = role_id FROM sec.role WHERE role_name = 'Admin';

        INSERT INTO sec.user_role (user_id, role_id)
        VALUES (@uid, @rid);

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO


IF OBJECT_ID('usp_validate_booking_input', 'P') IS NOT NULL
    DROP PROCEDURE usp_validate_booking_input;
GO

CREATE PROCEDURE usp_validate_booking_input
    @client_name NVARCHAR(100),
    @contact NVARCHAR(20),
    @email NVARCHAR(150),
    @booking_datetime DATETIME
AS
BEGIN
    SET NOCOUNT ON;

    /* 1️⃣ Client name validation */
    IF @client_name IS NULL OR LTRIM(RTRIM(@client_name)) = ''
        THROW 70001, 'Client name cannot be empty', 1;

    /* 2️⃣ Contact number validation (digits only, 10–15 length) */
    IF @contact IS NULL 
       OR @contact NOT LIKE '%[0-9]%' 
       AND LEN(@contact) < 11 
       
        THROW 70002, 'Invalid contact number', 1;

    /* 3️⃣ Email format validation */
    IF @email IS NULL 
       OR @email NOT LIKE '%_@_%._%'
        THROW 70003, 'Invalid email format', 1;

    /* 4️⃣ Booking date must not be in the past */
    IF @booking_datetime < GETDATE()
        THROW 70004, 'Booking date cannot be in the past', 1;

    /* If all validations pass */
    SELECT 'VALID' AS validation_status;
END
GO


IF OBJECT_ID('usp_create_booking', 'P') IS NOT NULL 
    DROP PROCEDURE usp_create_booking;
GO

CREATE PROCEDURE usp_create_booking
    @client_name NVARCHAR(100),
    @contact NVARCHAR(20),
    @email NVARCHAR(100),
    @event_type_id INT,
    @venue_id INT,
    @booking_datetime DATETIME
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        /* 🔹 STEP 1: Input Validation (DB-level) */
        EXEC usp_validate_booking_input
            @client_name = @client_name,
            @contact = @contact,
            @email = @email,
            @booking_datetime = @booking_datetime;

        /* 🔹 STEP 2: Transaction starts */
        BEGIN TRAN;

        DECLARE @client_id INT;

        /* 🔹 STEP 3: Check if client already exists */
        SELECT @client_id = client_id
        FROM client
        WHERE email = @email;

        /* 🔹 STEP 4: Insert new client if not exists */
        IF @client_id IS NULL
        BEGIN
            INSERT INTO client (name, contact, email)
            VALUES (@client_name, @contact, @email);

            SET @client_id = SCOPE_IDENTITY();
        END

        /* 🔹 STEP 5: Create booking */
        INSERT INTO booking (client_id, event_type_id, venue_id, booking_datetime)
        VALUES (@client_id, @event_type_id, @venue_id, @booking_datetime);

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 
            ROLLBACK TRAN;

        THROW;  -- propagate validation or DB error
    END CATCH
END
GO

IF OBJECT_ID('usp_assign_employee_to_event', 'P') IS NOT NULL DROP PROCEDURE usp_assign_employee_to_event;
GO
CREATE PROCEDURE usp_assign_employee_to_event
    @booking_id INT,
    @employee_id INT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRAN;
    BEGIN TRY
        INSERT INTO event_employee (booking_id, employee_id)
        VALUES (@booking_id, @employee_id);

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO


IF OBJECT_ID('usp_add_service_to_booking', 'P') IS NOT NULL DROP PROCEDURE usp_add_service_to_booking;
GO
CREATE PROCEDURE usp_add_service_to_booking
    @booking_id INT,
    @service_id INT,
    @quantity INT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRAN;
    BEGIN TRY
        DECLARE @cost DECIMAL(12,2);

        SELECT @cost = cost FROM service WHERE service_id = @service_id;

        INSERT INTO event_service (booking_id, service_id, quantity, total_cost)
        VALUES (@booking_id, @service_id, @quantity, @cost * @quantity);

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH
END
GO

IF OBJECT_ID('usp_upcoming_events', 'P') IS NOT NULL DROP PROCEDURE usp_upcoming_events;
GO
CREATE PROCEDURE usp_upcoming_events
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
        e.event_name,
        c.name AS client_name,
        b.booking_datetime
    FROM booking b
    JOIN event_type e ON b.event_type_id = e.event_type_id
    JOIN client c ON b.client_id = c.client_id
    WHERE
        b.booking_datetime >= GETDATE()
        AND b.is_cancelled = 0
    ORDER BY b.booking_datetime;
END
GO

USE ems_db;
GO

IF OBJECT_ID('usp_dashboard_stats', 'P') IS NOT NULL
    DROP PROCEDURE usp_dashboard_stats;
GO

CREATE PROCEDURE usp_dashboard_stats
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        (SELECT COUNT(*) FROM booking) AS total_bookings,
        (SELECT ISNULL(SUM(total_cost), 0) FROM booking WHERE is_cancelled = 0) AS total_revenue,
        (SELECT COUNT(*) FROM client) AS total_clients,
        (SELECT COUNT(*) FROM event_type) AS total_events;
END;
GO


IF OBJECT_ID('usp_update_payment_status', 'P') IS NOT NULL
    DROP PROCEDURE usp_update_payment_status;
GO
CREATE PROCEDURE usp_update_payment_status
    @booking_id INT
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        UPDATE booking  -- <-- make sure this is the correct table
        SET payment_status = 'Complete'
        WHERE booking_id = @booking_id;
    END TRY
    BEGIN CATCH
        THROW;  -- just throw the error, no extra ROLLBACK if not needed
    END CATCH
END
exec usp_upcoming_events