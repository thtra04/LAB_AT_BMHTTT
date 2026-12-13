/* ============================================================
   LAB2 - Chay 1 LAN trong SSMS (dang nhap Windows Authentication,
   tai khoan co quyen admin). Chon New Query, dan toan bo, bam Execute (F5).
   Script tao database LAB2_MaHoaHienDai, 2 bang, va login lab2_user.
   ============================================================ */

-- 1) Tao database + bang -------------------------------------------------
IF DB_ID(N'LAB2_MaHoaHienDai') IS NULL
    CREATE DATABASE LAB2_MaHoaHienDai;
GO
USE LAB2_MaHoaHienDai;
GO
IF OBJECT_ID(N'dbo.app_users', N'U') IS NULL
    CREATE TABLE dbo.app_users (
        user_id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        username NVARCHAR(40) NOT NULL UNIQUE,
        salt VARBINARY(16) NOT NULL,
        password_hash VARBINARY(32) NOT NULL,
        created_at DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
    );
GO
IF OBJECT_ID(N'dbo.crypto_history', N'U') IS NULL
    CREATE TABLE dbo.crypto_history (
        history_id BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        algorithm NVARCHAR(40) NOT NULL,
        operation NVARCHAR(16) NOT NULL,
        app_username NVARCHAR(40) NULL,
        input_length INT NOT NULL,
        output_length INT NOT NULL,
        created_at DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
    );
GO

-- 2) Tao login + cap quyen ----------------------------------------------
USE master;
GO
IF SUSER_ID(N'lab2_user') IS NULL
    CREATE LOGIN lab2_user WITH PASSWORD = 'LabUser@2026', CHECK_POLICY = ON;
GO
USE LAB2_MaHoaHienDai;
GO
IF DATABASE_PRINCIPAL_ID(N'lab2_user') IS NULL
    CREATE USER lab2_user FOR LOGIN lab2_user;
GO
IF IS_ROLEMEMBER(N'db_datareader', N'lab2_user') = 0
    ALTER ROLE db_datareader ADD MEMBER lab2_user;
IF IS_ROLEMEMBER(N'db_datawriter', N'lab2_user') = 0
    ALTER ROLE db_datawriter ADD MEMBER lab2_user;
GO

-- 3) Kiem tra ------------------------------------------------------------
SELECT name AS bang FROM sys.tables ORDER BY name;
PRINT 'LAB2 setup xong: database LAB2_MaHoaHienDai + login lab2_user / LabUser@2026';
GO
