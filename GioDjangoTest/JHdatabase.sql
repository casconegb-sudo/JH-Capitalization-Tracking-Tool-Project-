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

-- 2. Employee Table (without TeamManager foreign key initially)
CREATE TABLE Employee (
    EmployeeID CHAR(36) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(100) NOT NULL,
    DepartmentID CHAR(36),
    TeamID CHAR(36),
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
ADD TeamManager CHAR(36);

ALTER TABLE Team
ADD CONSTRAINT FK_TeamManager FOREIGN KEY (TeamManager) REFERENCES Employee(EmployeeID) ON DELETE SET NULL;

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
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE SET NULL
);

-- 6. WorkHours Table
CREATE TABLE WorkHours (
    EntryID CHAR(36) PRIMARY KEY,
    EmployeeID CHAR(36) NOT NULL,
    ProjectID CHAR(36) NOT NULL,
    YearMonth DATE NOT NULL,
    DaysWorked INT CHECK (DaysWorked BETWEEN 0 AND 31),
    HoursWorked INT CHECK (HoursWorked >= 0),
    ActualHours DECIMAL(5, 2) CHECK (ActualHours >= 0),
    EstimatedHours DECIMAL(5, 2) CHECK (EstimatedHours >= 0),
    EndOfMonthApproval BOOLEAN DEFAULT FALSE,
    CAPAllocation DECIMAL(5, 2) DEFAULT 0.00,
    HoursForecasted DECIMAL(5, 2) DEFAULT 0.00,
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID) ON DELETE CASCADE,
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID) ON DELETE CASCADE
);

-- 7. PTO (Paid Time Off) Table
CREATE TABLE PTO (
    PTOID CHAR(36) PRIMARY KEY,
    EmployeeID CHAR(36) NOT NULL,
    YearMonth DATE NOT NULL,
    PTOForecast DECIMAL(5, 2) CHECK (PTOForecast >= 0),
    ActualPTO DECIMAL(5, 2) CHECK (ActualPTO >= 0),
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID) ON DELETE CASCADE
);








-- Insert random data into Department
INSERT INTO Department (DepartmentID, Name) VALUES 
    (NEWID(), 'Research & Development'),
    (NEWID(), 'Marketing'),
    (NEWID(), 'Sales'),
    (NEWID(), 'Human Resources');

-- Insert random data into Account
INSERT INTO Account (AccountID, AccountName) VALUES 
    (NEWID(), 'Main Client Account'),
    (NEWID(), 'Premium Client Account'),
    (NEWID(), 'Standard Client Account');

-- Insert random data into Team
INSERT INTO Team (TeamID, TeamName) VALUES 
    (NEWID(), 'Product Team'),
    (NEWID(), 'Marketing Team'),
    (NEWID(), 'Sales Team');

-- Insert random data into Employee
-- Note: Replace TeamID and DepartmentID with actual UUIDs from inserted Teams and Departments.
INSERT INTO Employee (EmployeeID, Name, Email, Password, DepartmentID, TeamID) VALUES 
    (NEWID(), 'Alice Johnson', 'alice.johnson@example.com', 'password123', 
     (SELECT TOP 1 DepartmentID FROM Department WHERE Name = 'Research & Development'), 
     (SELECT TOP 1 TeamID FROM Team WHERE TeamName = 'Product Team')),
     
    (NEWID(), 'Bob Smith', 'bob.smith@example.com', 'password123', 
     (SELECT TOP 1 DepartmentID FROM Department WHERE Name = 'Marketing'), 
     (SELECT TOP 1 TeamID FROM Team WHERE TeamName = 'Marketing Team')),
     
    (NEWID(), 'Carol Williams', 'carol.williams@example.com', 'password123', 
     (SELECT TOP 1 DepartmentID FROM Department WHERE Name = 'Sales'), 
     (SELECT TOP 1 TeamID FROM Team WHERE TeamName = 'Sales Team')),
     
    (NEWID(), 'David Brown', 'david.brown@example.com', 'password123', 
     (SELECT TOP 1 DepartmentID FROM Department WHERE Name = 'Human Resources'), 
     NULL);

-- Update Team to assign a TeamManager (using existing EmployeeIDs)
UPDATE Team SET TeamManager = 
    (SELECT EmployeeID FROM Employee WHERE Name = 'Alice Johnson') WHERE TeamName = 'Product Team';
UPDATE Team SET TeamManager = 
    (SELECT EmployeeID FROM Employee WHERE Name = 'Bob Smith') WHERE TeamName = 'Marketing Team';
UPDATE Team SET TeamManager = 
    (SELECT EmployeeID FROM Employee WHERE Name = 'Carol Williams') WHERE TeamName = 'Sales Team';

-- Insert random data into Project
-- Note: Replace AccountID with actual UUIDs from inserted Accounts.
INSERT INTO Project (ProjectID, ProjectName, AccountID) VALUES 
    (NEWID(), 'Project Alpha', (SELECT TOP 1 AccountID FROM Account WHERE AccountName = 'Main Client Account')),
    (NEWID(), 'Project Beta', (SELECT TOP 1 AccountID FROM Account WHERE AccountName = 'Premium Client Account')),
    (NEWID(), 'Project Gamma', (SELECT TOP 1 AccountID FROM Account WHERE AccountName = 'Standard Client Account'));

-- Insert random data into WorkHours
-- Note: Replace EmployeeID and ProjectID with actual UUIDs from inserted Employees and Projects.
INSERT INTO WorkHours (EntryID, EmployeeID, ProjectID, YearMonth, DaysWorked, HoursWorked, ActualHours, EstimatedHours, EndOfMonthApproval) VALUES 
    (NEWID(), (SELECT TOP 1 EmployeeID FROM Employee WHERE Name = 'Alice Johnson'), 
     (SELECT TOP 1 ProjectID FROM Project WHERE ProjectName = 'Project Alpha'), '2024-10-01', 20, 160, 155.5, 160, TRUE),
     
    (NEWID(), (SELECT TOP 1 EmployeeID FROM Employee WHERE Name = 'Bob Smith'), 
     (SELECT TOP 1 ProjectID FROM Project WHERE ProjectName = 'Project Beta'), '2024-10-01', 22, 170, 165.2, 170, TRUE),
     
    (NEWID(), (SELECT TOP 1 EmployeeID FROM Employee WHERE Name = 'Carol Williams'), 
     (SELECT TOP 1 ProjectID FROM Project WHERE ProjectName = 'Project Gamma'), '2024-10-01', 18, 144, 140, 150, FALSE);

-- Insert random data into PTO
-- Note: Replace EmployeeID with actual UUIDs from inserted Employees.
INSERT INTO PTO (PTOID, EmployeeID, YearMonth, PTOForecast, ActualPTO) VALUES 
    (NEWID(), (SELECT TOP 1 EmployeeID FROM Employee WHERE Name = 'Alice Johnson'), '2024-10-01', 5.5, 4),
    (NEWID(), (SELECT TOP 1 EmployeeID FROM Employee WHERE Name = 'Bob Smith'), '2024-10-01', 6, 6),
    (NEWID(), (SELECT TOP 1 EmployeeID FROM Employee WHERE Name = 'Carol Williams'), '2024-10-01', 4.5, 4.8);