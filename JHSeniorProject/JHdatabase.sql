-- Database Schema for JHdatabase
-- Created by: Giovanni Cascone
-- Created: October 2024
-- Modified by: Ryan Medlin
-- Last Modified: January 2025
-- This script creates the database schema for the JHdatabase and currently holds dummy information for testing purposes.

-- Drop the database if it exists
DROP DATABASE IF EXISTS JHdatabase;

-- Create the database
CREATE DATABASE JHdatabase;

-- Switch to the new database
USE JHdatabase;

-- Drop tables if they exist
DROP TABLE IF EXISTS Employee, Department, Team, Project, Account, WorkHours, DisplayValues;

-- 1. Department Table
CREATE TABLE Department (
    DepartmentID CHAR(36) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL
);

-- 2. Employee Table (with separate FirstName, LastName, and JH ID)
CREATE TABLE Employee (
    EmployeeID CHAR(36) PRIMARY KEY, -- Hidden UUID
    JHID CHAR(6) UNIQUE NOT NULL, -- Visible 6-digit JH ID
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(100) NOT NULL,
    DepartmentID CHAR(36),
    TeamID CHAR(36),
    IsManager BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID) ON DELETE SET NULL
);

-- 3. Team Table (without TeamManager foreign key initially)
CREATE TABLE Team (
    TeamID CHAR(36) PRIMARY KEY,
    TeamName VARCHAR(100) NOT NULL
);


ALTER TABLE Team
ADD TeamManager CHAR(36);

ALTER TABLE Team
ADD FOREIGN KEY (TeamManager) REFERENCES Employee(EmployeeID) ON DELETE SET NULL;

-- 4. Account Table
CREATE TABLE Account (
    AccountID CHAR(36) PRIMARY KEY,
    AccountName VARCHAR(100) NOT NULL
);

-- 5. Project Table
CREATE TABLE Project (
    ProjectID CHAR(36) PRIMARY KEY,
    ProjectName VARCHAR(100) NOT NULL,
    AccountID CHAR(36),
    Percentile DECIMAL(5, 2) DEFAULT 0.00,
    ProjectManager CHAR(36),
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE SET NULL,
    FOREIGN KEY (ProjectManager) REFERENCES Employee(EmployeeID) ON DELETE SET NULL
);


-- 6. WorkHours Table (UPDATED)
CREATE TABLE WorkHours (
    year_month DATE NOT NULL PRIMARY KEY,
    MonthHours INT CHECK (MonthHours >= 0),
    MonthDays INT AS (MonthHours / 8) STORED
);


-- Table used to store values for display purposes and CSV generation
CREATE TABLE DisplayValues (
    EntryID CHAR(36) PRIMARY KEY,
    JHID CHAR(6) NOT NULL,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    TeamName VARCHAR(100),
    ProjectName VARCHAR(100),
    DepartmentName VARCHAR(100),
    PTOForecast DECIMAL(5, 2) DEFAULT 0.00,
    Percent DECIMAL(5, 2) DEFAULT 0.00,
    EOMApproval BOOLEAN DEFAULT FALSE,
    HoursForecasted DECIMAL(5, 2) DEFAULT 0.00,
    PTOActual DECIMAL(5, 2) DEFAULT 0.00,
    ActualHours DECIMAL(5, 2) DEFAULT 0.00,
    PercentDifference DECIMAL(5, 2) DEFAULT 0.00,
    year_month DATE NOT NULL,
    FOREIGN KEY (year_month) REFERENCES WorkHours(year_month) ON DELETE CASCADE
);

-- 8. MonthlyHistory Table (Frozen Historical Uploads)
DROP TABLE IF EXISTS MonthlyHistory;

CREATE TABLE MonthlyHistory (
    HistoryID CHAR(36) PRIMARY KEY,
    JHID CHAR(6) NOT NULL,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Team VARCHAR(100),
    Department VARCHAR(100),
    Project VARCHAR(100),
    PTOForecast DECIMAL(6,2),
    Percent DECIMAL(6,2),
    EOMApproval VARCHAR(50),
    HoursForecasted DECIMAL(6,2),
    PTOActual DECIMAL(6,2),
    ActualHours DECIMAL(6,2),
    PercentDiff DECIMAL(6,2),
    year_month DATE NOT NULL
);



-- Insert Dummy Data into Tables
-- Insert random data into Department
INSERT INTO Department (DepartmentID, Name) VALUES 
    (UUID(), 'Research & Development'),
    (UUID(), 'Marketing'),
    (UUID(), 'Sales'),
    (UUID(), 'Human Resources');

-- Insert random data into Account
INSERT INTO Account (AccountID, AccountName) VALUES 
    (UUID(), 'Main Client Account'),
    (UUID(), 'Premium Client Account'),
    (UUID(), 'Standard Client Account');

-- Insert random data into Team
INSERT INTO Team (TeamID, TeamName) VALUES 
    (UUID(), 'Product Team'),
    (UUID(), 'Marketing Team'),
    (UUID(), 'Sales Team');

-- Insert random data into Employee
-- Example JH IDs generated manually. In production, generate dynamically.
INSERT INTO Employee (EmployeeID, JHID, FirstName, LastName, Email, Password) VALUES 
    (UUID(), '100001', 'Alice', 'Johnson', 'alice.johnson@example.com', 'password123'),
     
    (UUID(), '100002', 'Bob', 'Smith', 'bob.smith@example.com', 'password123'),
     
    (UUID(), '100003', 'Carol', 'Williams', 'carol.williams@example.com', 'password123'),

    (UUID(), '100004', 'David', 'Brown', 'david.brown@example.com', 'password123');


-- Update Team to assign a TeamManager (using existing EmployeeIDs)
UPDATE Team SET TeamManager = 
    (SELECT EmployeeID FROM Employee WHERE JHID = '100001') WHERE TeamName = 'Product Team';
UPDATE Team SET TeamManager = 
    (SELECT EmployeeID FROM Employee WHERE JHID = '100002') WHERE TeamName = 'Marketing Team';
UPDATE Team SET TeamManager = 
    (SELECT EmployeeID FROM Employee WHERE JHID = '100003') WHERE TeamName = 'Sales Team';

-- Insert random data into Project
INSERT INTO Project (ProjectID, ProjectName, AccountID) VALUES 
    (UUID(), 'Project Alpha', (SELECT AccountID FROM Account WHERE AccountName = 'Main Client Account' LIMIT 1)),
    (UUID(), 'Project Beta', (SELECT AccountID FROM Account WHERE AccountName = 'Premium Client Account' LIMIT 1)),
    (UUID(), 'Project Gamma', (SELECT AccountID FROM Account WHERE AccountName = 'Standard Client Account' LIMIT 1));

-- Insert data into WorkHours
INSERT INTO WorkHours (year_month, MonthHours) VALUES
    ('2023-07-01', 168),
    ('2023-08-01', 184),
    ('2023-09-01', 168),
    ('2023-10-01', 176),
    ('2023-11-01', 176),
    ('2023-12-01', 168),
    ('2024-01-01', 186),
    ('2024-02-01', 168),
    ('2024-03-01', 168),
    ('2024-04-01', 176),
    ('2024-05-01', 184),
    ('2024-06-01', 160),
    ('2024-07-01', 168),
    ('2024-08-01', 184),
    ('2024-09-01', 168),
    ('2024-10-01', 176),
    ('2024-11-01', 176),
    ('2024-12-01', 168),
    ('2025-01-01', 186),
    ('2025-02-01', 168),
    ('2025-03-01', 168),
    ('2025-04-01', 176),
    ('2025-05-01', 184),
    ('2025-06-01', 160);


