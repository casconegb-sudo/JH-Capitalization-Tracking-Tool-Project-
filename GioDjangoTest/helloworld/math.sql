-- Select all entries from WorkHours
SELECT EntryID, HoursWorked FROM WorkHours;

-- Update CAPAllocation for each entry
UPDATE WorkHours
SET CAPAllocation = (HoursWorked / 173.33) * 100

-- Calculate HoursForecasted for each entry in WorkHours
UPDATE WorkHours
SET HoursForecasted = (
    SELECT 
        CASE 
            WHEN (WorkHours.HoursWorked * 0.70) - (PTO.PTOForecast * 8) > 0 
            THEN (WorkHours.HoursWorked * 0.70) - (PTO.PTOForecast * 8)
            ELSE 0 
        END
    FROM PTO 
    WHERE WorkHours.EmployeeID = PTO.EmployeeID
    AND WorkHours.YearMonth = PTO.YearMonth
)
WHERE EXISTS (
    SELECT 1
    FROM PTO 
    WHERE WorkHours.EmployeeID = PTO.EmployeeID
    AND WorkHours.YearMonth = PTO.YearMonth
);

-- Calculate ActualPTO for each entry in PTO
UPDATE PTO 
SET ActualPTO = (
    SELECT (WorkHours.ActualHours - PTO.PTOForecast) / 8
    FROM WorkHours
    WHERE WorkHours.EmployeeID = PTO.EmployeeID
    AND WorkHours.YearMonth = PTO.YearMonth
)
WHERE EXISTS (
    SELECT 1
    FROM WorkHours
    WHERE WorkHours.EmployeeID = PTO.EmployeeID
    AND WorkHours.YearMonth = PTO.YearMonth
);