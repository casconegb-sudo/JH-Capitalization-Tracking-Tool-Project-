# Math_Functions
# Created by: Joshua Freeman
# Created on: February 2025
# This program stores the various functions that are called in the forms file.

#This is the function that calculates the CAP allocation
def CAPallocation(hoursworked):
    return (hoursworked / 173.33) * 100

#This calculates the hours forcasted for the month. It utilzes the hours worked of the previous month, so be sure to call for the previous month's hours worked in the display form.
def HoursForcast(hoursworked, percentage, PTOforecast):
    #print(f"hoursworked: {hoursworked}, PERCENTAGE: {percentage}, PTOforecast: {PTOforecast}") #DEBUGGING
    result = (hoursworked * percentage) - (PTOforecast * 8)
    return max(result, 1)  # Ensure at least 1 hour for calculations


#This calculates the actual Paid Time Off
def PTOactual (hoursworked):
    return (176 - hoursworked) / 8

#This calculates the actual hours worked that month, uses the percentage of hours worked and the hours worked of the previous month
def ActualHours (hoursworked, percentage):
    if (hoursworked * percentage < 173.33):
        return hoursworked * percentage
    else:
        return hoursworked

#This calculates the difference between the predicted hours and the actual hours
def PercentDifference(actualhours, hoursforecasted):
    if (hoursforecasted > 0):
        return (actualhours - hoursforecasted) / hoursforecasted
    else:
        return 0