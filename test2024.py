#Test for Senior Project
#Jack Henry Team 2024-25
#Created by: Ryan Medlin
#Last Updated: 10/2/2024


#Sets all the arrays
teams = {'Orion', 'Jupiter', 'Apollo'}
roles = {'Manager', 'Employee'}
departments = {'123467', '789101', '112233'}
managers = {'John', 'Jane', 'Jack'}
employees = {'Jim', 'Jill', 'Jenny'}

data = {}

#Creates a user
def createUser():
    #Gets the user's name and ID
    name = input("Enter Name: ")
    uID = input("Enter ID: ")

    #Shows the teams and has the user select one
    #Throws error if not in array
    print("Teams: " + str(teams))
    team = input("Select Team: ")
    if team not in teams:
        print("Team not found")
        return

    #Shows the roles and has the user select one
    #Throws error if not in array
    #Prints the corresponding array based off the selected role
    print("Roles: " + str(roles))
    role = input("Select Role: ")
    if role not in roles:
        print("Role not found")
        return
    if role == 'Manager':
        managers.add(name)
        print(managers)
    if role == 'Employee':
        employees.add(name)
        print(employees)

#Creates a team
def createTeam():
    #Gets the team's name and ID
    name = input("Enter Team Name: ")
    tID = input("Enter Team ID: ")

    #Shows the managers and has the user select one
    #Throws error if not in array
    print("Managers: " + str(managers))
    manager = input("Select Manager: ")
    if manager not in managers:
        print("Manager not found")
        return

    #Shows the departments and has the user select one
    #Throws error if not in array
    print("Departments: " + str(departments))
    department = input("Select Department: ")
    if department not in departments:
        print("Department not found")
        return

    #Adds the team to the teams array
    #Prints the teams array
    teams.add(name)
    print(teams)

#Creates a department
def createDepartment():
    #Gets the department's ID and prints the departments array
    dID = input("Enter ID: ")
    departments.add(dID)

#Tests the createUser function
q1 = input("Would you like to create a user? (y/n) ").upper()
if q1 == 'Y':
    createUser()
#Tests the createTeam function
q2 = input("Would you like to create a team? (y/n) ").upper()
if q2 == 'Y':
    createTeam()
#Tests the createDepartment function
q3 = input("Would you like to create a department? (y/n) ").upper()
if q3 == 'Y':
    createDepartment()