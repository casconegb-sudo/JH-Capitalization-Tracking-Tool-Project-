-- Update CAPAllocation for each entry
UPDATE WorkHours
SET CAPAllocation = (WorkHours.HoursWorked / 173.33) * 100;


-- Calculate ActualHours for each entry in WorkHours
UPDATE WorkHours
SET ActualHours = CASE WHEN (WorkHours.HoursWorked * 0.70) < 173.33 THEN WorkHours.HoursWorked * 0.70 ELSE WorkHours.HoursWorked END;

-- Calculate HoursForecasted for each entry in WorkHours
UPDATE WorkHours
SET HoursForecasted = (
    SELECT 
        CASE 
            WHEN (PreviousMonth.ActualHours * 0.70) > 0 
            THEN (PreviousMonth.ActualHours * 0.70) - (PreviousPTO.PTOForecast * 8)
            ELSE 0 
        END
    FROM WorkHours AS PreviousMonth
    JOIN PTO AS PreviousPTO ON PreviousMonth.EmployeeID = PreviousPTO.EmployeeID 
        AND PreviousMonth.YearMonth = DATEADD(MONTH, -1, WorkHours.YearMonth)
    WHERE PreviousMonth.EmployeeID = WorkHours.EmployeeID
    AND PreviousMonth.YearMonth = DATEADD(MONTH, -1, WorkHours.YearMonth)
)
WHERE EXISTS (
    SELECT 1
    FROM WorkHours AS PreviousMonth
    WHERE PreviousMonth.EmployeeID = WorkHours.EmployeeID
    AND PreviousMonth.YearMonth = DATEADD(MONTH, -1, WorkHours.YearMonth)
);

-- Calculate ActualPTO for each entry in PTO
UPDATE PTO 
SET ActualPTO = (
    SELECT (176 - WorkHours.ActualHours) / 8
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

-- Update the PercentDiff column with the calculated values
UPDATE WorkHours
SET PercentDiff = CASE WHEN HoursForecasted > 0 THEN (ActualHours - HoursForecasted) / HoursForecasted ELSE 0 END
WHERE HoursForecasted IS NOT NULL;