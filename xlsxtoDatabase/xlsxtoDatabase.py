import pandas as pd
import mysql.connector
from mysql.connector import Error

# Function to create a database connection
def create_db_connection(host_name, user_name, user_password, db_name):
    connection = None
    try:
        connection = mysql.connector.connect(
            host=host_name,
            user=user_name,
            password=user_password,
            database=db_name
        )
        print("Connection to MySQL DB successful")
    except Error as e:
        print(f"The error '{e}' occurred")
    
    return connection

# Function to create a table
def create_table(connection):
    cursor = connection.cursor()
    create_table_query = """
    CREATE TABLE IF NOT EXISTS JackHenry (
        id INT PRIMARY KEY,
        name VARCHAR(100),
        age INT,
        department VARCHAR(100)
    );
    """
    try:
        cursor.execute(create_table_query)
        connection.commit()
        print("Table created successfully")
    except Error as e:
        print(f"The error '{e}' occurred")

# Function to import data from Excel and insert into the database
def import_data_from_excel(connection, file_path):
    df = pd.read_excel(file_path)
    
    # Print DataFrame to check its contents and column names
    print("DataFrame Contents:")
    print(df.head())  # Display first few rows
    print("Column Names:")
    print(df.columns.tolist())  # Display column names as a list

    
    column_mapping = {
        'id': 'id',            
        'name': 'name',        
        'age': 'age',          
        'department': 'department'  
    }
    
    # Check if the expected columns exist in the DataFrame
    for key in column_mapping:
        if column_mapping[key] not in df.columns:
            print(f"Warning: Column '{column_mapping[key]}' not found in the Excel file.")
    
    # Convert DataFrame columns to correct types, handling missing columns
    try:
        df = df.astype({
            column_mapping['id']: int,
            column_mapping['name']: str,
            column_mapping['age']: int,
            column_mapping['department']: str
        })
    except KeyError as e:
        print(f"KeyError: {e}. Please check the column names in your Excel file.")
        return  # Exit the function if there is an error

    cursor = connection.cursor()
    for _, row in df.iterrows():
        insert_query = """
        INSERT INTO employees (id, name, age, department) VALUES (%s, %s, %s, %s);
        """
        cursor.execute(insert_query, tuple(row))
    connection.commit()
    print("Data imported successfully")

# Main execution
if __name__ == "__main__":
    # Update these values with your actual database details
    connection = create_db_connection("localhost", "root", "12345678", "Gio")
    create_table(connection)
    import_data_from_excel(connection, "import.xlsx")  # Replace with your actual Excel file path
