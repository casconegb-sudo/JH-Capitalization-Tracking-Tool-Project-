-- Database Schema for JHdatabase
-- Created by: Giovanni Cascone
-- Created: October 2024
-- Last Modified: April 2025

DROP DATABASE IF EXISTS JHdatabase;
CREATE DATABASE JHdatabase;
USE JHdatabase;

-- Drop existing tables in correct dependency order
DROP TABLE IF EXISTS WorkHours, PTO, TeamEmployees, Project, Employee, Team, Department, MonthlyHistory;

-- 1. Department
CREATE TABLE Department (
    DepartmentID CHAR(36) PRIMARY KEY,
    Name VARCHAR(100) NOT NULL
);

-- 2. Team (without TeamManager FK for now)
CREATE TABLE Team (
    TeamID CHAR(36) PRIMARY KEY,
    TeamName VARCHAR(100) NOT NULL
);

-- 3. Employee (FKs added *after* Team table exists, skip FK here)
CREATE TABLE Employee (
    EmployeeID CHAR(36) PRIMARY KEY,
    JHID CHAR(8) UNIQUE NOT NULL,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(100) NOT NULL,
    DepartmentID CHAR(36),
    TeamID CHAR(36),
    IsManager BOOLEAN DEFAULT FALSE
);

-- 4. Alter Employee to add FK after both Department & Team exist
ALTER TABLE Employee
    ADD FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID) ON DELETE SET NULL,
    ADD FOREIGN KEY (TeamID) REFERENCES Team(TeamID) ON DELETE SET NULL;

-- 5. Now add TeamManager to Team
ALTER TABLE Team
    ADD TeamManager CHAR(36),
    ADD FOREIGN KEY (TeamManager) REFERENCES Employee(EmployeeID) ON DELETE SET NULL;

-- 6. Project
CREATE TABLE Project (
    ProjectID CHAR(36) PRIMARY KEY,
    ProjectName VARCHAR(100) NOT NULL,
    ProjectManager CHAR(36),
    FOREIGN KEY (ProjectManager) REFERENCES Employee(EmployeeID) ON DELETE SET NULL
);

-- 7. WorkHours
CREATE TABLE WorkHours (
    EntryID CHAR(36) PRIMARY KEY,
    EmployeeID CHAR(36) NOT NULL,
    ProjectID CHAR(36),
    TeamID CHAR(36),
    Percentile DECIMAL(5, 2) DEFAULT 0.00, 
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
    FOREIGN KEY (ProjectID) REFERENCES Project(ProjectID) ON DELETE SET NULL,
    FOREIGN KEY (TeamID) REFERENCES Team(TeamID) ON DELETE SET NULL
);

-- 8. PTO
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

-- 9. TeamEmployees
CREATE TABLE TeamEmployees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    team_id CHAR(36) NOT NULL,
    employee_id CHAR(36) NOT NULL,
    FOREIGN KEY (team_id) REFERENCES Team(TeamID) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES Employee(EmployeeID) ON DELETE CASCADE,
    UNIQUE (team_id, employee_id)
);

-- 10. MonthlyHistory
CREATE TABLE MonthlyHistory (
    HistoryID CHAR(36) PRIMARY KEY,
    JHID CHAR(8) NOT NULL,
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


-- Insert Dummy Data
INSERT INTO Department (DepartmentID, Name) VALUES 
(UUID(), 'Research & Development'),
(UUID(), 'Marketing'),
(UUID(), 'Sales'),
(UUID(), 'Human Resources');

INSERT INTO Team (TeamID, TeamName) VALUES 
(UUID(), 'Product Team'),
(UUID(), 'Marketing Team'),
(UUID(), 'Sales Team');

INSERT INTO Employee (EmployeeID, JHID, FirstName, LastName, Email, Password, DepartmentID, TeamID) VALUES 
(UUID(), '100001', 'Alice', 'Johnson', 'alice.johnson@example.com', 'password123', 
 (SELECT DepartmentID FROM Department WHERE Name = 'Research & Development' LIMIT 1), 
 (SELECT TeamID FROM Team WHERE TeamName = 'Product Team' LIMIT 1)),
(UUID(), '100002', 'Bob', 'Smith', 'bob.smith@example.com', 'password123', 
 (SELECT DepartmentID FROM Department WHERE Name = 'Marketing' LIMIT 1), 
 (SELECT TeamID FROM Team WHERE TeamName = 'Marketing Team' LIMIT 1)),
(UUID(), '100003', 'Carol', 'Williams', 'carol.williams@example.com', 'password123', 
 (SELECT DepartmentID FROM Department WHERE Name = 'Sales' LIMIT 1), 
 (SELECT TeamID FROM Team WHERE TeamName = 'Sales Team' LIMIT 1));

UPDATE Team SET TeamManager = (SELECT EmployeeID FROM Employee WHERE JHID = '100001') WHERE TeamName = 'Product Team';
UPDATE Team SET TeamManager = (SELECT EmployeeID FROM Employee WHERE JHID = '100002') WHERE TeamName = 'Marketing Team';
UPDATE Team SET TeamManager = (SELECT EmployeeID FROM Employee WHERE JHID = '100003') WHERE TeamName = 'Sales Team';

INSERT INTO Project (ProjectID, ProjectName) VALUES 
(UUID(), 'Project Alpha'), 
(UUID(), 'Project Beta'), 
(UUID(), 'Project Gamma');

INSERT INTO WorkHours (EntryID, EmployeeID, ProjectID, YearMonth, DaysWorked, HoursWorked, ActualHours, EstimatedHours, EndOfMonthApproval) VALUES 
(UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100001'), (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Alpha'), '2025-04-01', 20, 160, 155.5, 160, TRUE),
(UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100002'), (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Beta'), '2025-04-01', 22, 170, 165.2, 170, TRUE),
(UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100003'), (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Gamma'), '2025-04-01', 18, 144, 140, 150, FALSE);

INSERT INTO PTO (PTOID, EmployeeID, ProjectID, TeamID, YearMonth, PTOForecast, ActualPTO) VALUES 
(UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100001'), (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Alpha'), (SELECT TeamID FROM Team WHERE TeamName = 'Product Team'), '2025-04-01', 5.5, 4),
(UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100002'), (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Beta'), (SELECT TeamID FROM Team WHERE TeamName = 'Marketing Team'), '2025-04-01', 6.0, 6),
(UUID(), (SELECT EmployeeID FROM Employee WHERE JHID = '100003'), (SELECT ProjectID FROM Project WHERE ProjectName = 'Project Gamma'), (SELECT TeamID FROM Team WHERE TeamName = 'Sales Team'), '2025-04-01', 4.5, 4.8);
