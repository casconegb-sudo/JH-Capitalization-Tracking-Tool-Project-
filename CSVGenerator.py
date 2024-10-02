import csv

# Method to generate a CSV file with project details
def generate_csv(file_name):
    with open(file_name, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Writing CSV data
        writer.writerow(["Project Gio", " Jack Henry"])
        writer.writerow(["Project Ryan", " Jack Henry"])
        writer.writerow(["Project Josh", " Jack Henry"])
    print("CSV file generated successfully.")

# Method to print the contents of the CSV file
def print_csv(file_name):
    with open(file_name, mode='r') as file:
        reader = csv.reader(file)
        for row in reader:
            print(', '.join(row))

if __name__ == "__main__":
    file_name = 'projects1.csv'

    # Generate the CSV file
    generate_csv(file_name)

    # Print the CSV file content
    print_csv(file_name)
