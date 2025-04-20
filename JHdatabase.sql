-- Database Schema for JHdatabase
-- Created by: Giovanni Cascone
-- Created: October 2024
-- Modified by: Ryan Medlin
-- Last Modified: January 2025
-- Modified by: Giovanni Cascone
-- Last Modified: April 2025
-- This script creates the database schema for the JHdatabase and currently holds dummy information for testing purposes.

-- Drop the database if it exists
DROP DATABASE IF EXISTS JHdatabase;

-- Create the database
CREATE DATABASE JHdatabase;

-- Switch to the new database
USE JHdatabase;

-- Drop tables if they exist
DROP TABLE IF EXISTS Employee, Department, Team, Project, Account, WorkHours, PTO;

-- 1. Department Table
CREATE TABLE Department (
    DepartmentID CHAR(36) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL
);

-- 2. Employee Table (with separate FirstName, LastName, and JH ID)
CREATE TABLE Employee (
    EmployeeID CHAR(36) PRIMARY KEY,
    JHID CHAR(6) UNIQUE NOT NULL,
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

-- Alter Employee and Team Tables to Add Foreign Key Constraints
ALTER TABLE Employee
ADD FOREIGN KEY (TeamID) REFERENCES Team(TeamID) ON DELETE SET NULL;

ALTER TABLE Team
ADD TeamManager CHAR(36),
ADD FOREIGN KEY (TeamManager) REFERENCES Employee(EmployeeID) ON DELETE SET NULL;

-- 4. TeamEmployees (Join table for ManyToMany between Team and Employee)
CREATE TABLE TeamEmployees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    team_id CHAR(36) NOT NULL,
    employee_id CHAR(36) NOT NULL,
    FOREIGN KEY (team_id) REFERENCES Team(TeamID) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES Employee(EmployeeID) ON DELETE CASCADE,
    UNIQUE (team_id, employee_id)
);


-- 5. Account Table
CREATE TABLE Account (
    AccountID CHAR(36) PRIMARY KEY,
    AccountName VARCHAR(100) NOT NULL
);

-- 6. Project Table
CREATE TABLE Project (
    ProjectID CHAR(36) PRIMARY KEY,
    ProjectName VARCHAR(100) NOT NULL,
    AccountID CHAR(36),
    Percentile DECIMAL(5, 2) DEFAULT 0.00,
    ProjectManager CHAR(36),
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE SET NULL,
    FOREIGN KEY (ProjectManager) REFERENCES Employee(EmployeeID) ON DELETE SET NULL
);


-- 7. WorkHours Table (UPDATED)
CREATE TABLE WorkHours (
    EntryID CHAR(36) PRIMARY KEY,
    EmployeeID CHAR(36) NOT NULL,
    ProjectID CHAR(36),
    TeamID CHAR(36),
    YearMonth DATE NOT NULL,
    DaysWorked INT CHECK (DaysWorked BETWEEN 0 AND 31),
    HoursWorked INT CHECK (HoursWorked >= 0),
    ActualHours DECIMAL(5, 2) CHECK (ActualHours >= 0),
    EstimatedHours DECIMAL(5, 2) CHECK (EstimatedHours >= 0),
    EndOfMonthApproval BOOLEAN DEFAULT FALSE,
    Hours_Forecasted DECIMAL(5, 2) DEFAULT 0.00,
    PTO_Actual_Days DECIMAL(5, 2) DEFAULT 0.00,
    Percent_Diff DECIMAL(7, 2) DEFAULT 0.00,
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID) ON DELETE CASCADE,
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID) ON DELETE SET NULL
);


-- 8. PTO (Paid Time Off) Table
CREATE TABLE PTO (
    PTOID CHAR(36) PRIMARY KEY,
    EmployeeID CHAR(36) NOT NULL,
    ProjectID CHAR(36) NOT NULL,
    TeamID CHAR(36),
    YearMonth DATE NOT NULL,
    PTOForecast DECIMAL(5, 2) CHECK (PTOForecast >= 0),
    ActualPTO DECIMAL(5, 2) CHECK (ActualPTO >= 0),
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID) ON DELETE CASCADE,
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID) ON DELETE CASCADE,
    FOREIGN KEY (TeamID) REFERENCES Team(TeamID) ON DELETE SET NULL,
    CONSTRAINT unique_pto_entry UNIQUE (EmployeeID, ProjectID, TeamID, YearMonth)
);


-- 9. MonthlyHistory Table (Frozen Historical Uploads)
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
    YearMonth DATE NOT NULL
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
INSERT INTO Employee (EmployeeID, JHID, FirstName, LastName, Email, Password, DepartmentID, TeamID) VALUES 
    (UUID(), '100001', 'Alice', 'Johnson', 'alice.johnson@example.com', 'password123', 
     (SELECT DepartmentID FROM Department WHERE Name = 'Research & Development' LIMIT 1), 
     (SELECT TeamID FROM Team WHERE TeamName = 'Product Team' LIMIT 1)),
     
    (UUID(), '100002', 'Bob', 'Smith', 'bob.smith@example.com', 'password123', 
     (SELECT DepartmentID FROM Department WHERE Name = 'Marketing' LIMIT 1), 
     (SELECT TeamID FROM Team WHERE TeamName = 'Marketing Team' LIMIT 1)),
     
    (UUID(), '100003', 'Carol', 'Williams', 'carol.williams@example.com', 'password123', 
     (SELECT DepartmentID FROM Department WHERE Name = 'Sales' LIMIT 1), 
     (SELECT TeamID FROM Team WHERE TeamName = 'Sales Team' LIMIT 1)),
     
    (UUID(), '100004', 'David', 'Brown', 'david.brown@example.com', 'password123', 
     (SELECT DepartmentID FROM Department WHERE Name = 'Human Resources' LIMIT 1), 
     NULL);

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

-- Insert random data into WorkHours
INSERT INTO WorkHours (EntryID, EmployeeID, ProjectID, YearMonth, DaysWorked, HoursWorked, ActualHours, EstimatedHours, EndOfMonthApproval) VALUES 
    (UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100001' LIMIT 1), 
     (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Alpha' LIMIT 1), '2025-04-01', 20, 160, 155.5, 160, TRUE),
     
    (UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100002' LIMIT 1), 
     (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Beta' LIMIT 1), '2025-04-01', 22, 170, 165.2, 170, TRUE),
     
    (UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100003' LIMIT 1), 
     (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Gamma' LIMIT 1), '2025-04-01', 18, 144, 140, 150, FALSE);

-- Insert random data into PTO
-- Insert updated data into PTO (matching Employee, Team, and Project)
INSERT INTO PTO (PTOID, EmployeeID, ProjectID, TeamID, YearMonth, PTOForecast, ActualPTO) VALUES 
    (
        UUID(),
        (SELECT EmployeeID FROM Employee WHERE JHID = '100001' LIMIT 1),
        (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Alpha' LIMIT 1),
        (SELECT TeamID FROM Team WHERE TeamName = 'Product Team' LIMIT 1),
        '2025-04-01',
        5.5,
        4
    ),
    (
        UUID(),
        (SELECT EmployeeID FROM Employee WHERE JHID = '100002' LIMIT 1),
        (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Beta' LIMIT 1),
        (SELECT TeamID FROM Team WHERE TeamName = 'Marketing Team' LIMIT 1),
        '2025-04-01',
        6.0,
        6
    ),
    (
        UUID(),
        (SELECT EmployeeID FROM Employee WHERE JHID = '100003' LIMIT 1),
        (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Gamma' LIMIT 1),
        (SELECT TeamID FROM Team WHERE TeamName = 'Sales Team' LIMIT 1),
        '2025-04-01',
        4.5,
        4.8
    );
