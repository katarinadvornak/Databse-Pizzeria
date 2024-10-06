import mysql.connector
from mysql.connector import Error
import hashlib

class UserServices:
    def __init__(self, db):
        self.db = db
    
    def login(self, username, password):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "SELECT * FROM customers WHERE username = %s AND password = %s"
            
            # Hash the password before comparison
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            
            cursor.execute(query, (username, hashed_password))
            result = cursor.fetchone()
            
            if result:
                print("Login successful!")
                return result
            else:
                print("Login failed. Please check your username and password.")
                return None
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def register(self, name, gender, birthdate, phone_number, address, username, password, postal_code):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Check if the username already exists
            cursor.execute("SELECT username FROM customers WHERE username = %s", (username,))
            if cursor.fetchone():
                print("Username already exists. Please choose a different username.")
                return False

            # Hash the password before storing it
            hashed_password = hashlib.sha256(password.encode()).hexdigest()

            # Insert the new customer into the database
            query = """
                INSERT INTO customers (name, gender, birthdate, phone_number, address, username, password, postal_code) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (name, gender, birthdate, phone_number, address, username, hashed_password, postal_code))
            connection.commit()

            print(f"Customer {name} successfully registered!")
            return True

        except Error as e:
            print(f"Error: {e}")
            return False
        finally:
            cursor.close()
    
    def update_pizza_count(self, customer_id, number_of_pizzas):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "UPDATE customers SET total_pizzas_ordered = total_pizzas_ordered + %s WHERE id = %s"
            
            cursor.execute(query, (number_of_pizzas, customer_id))
            connection.commit()
            print(f"{number_of_pizzas} pizzas added to customer {customer_id}'s order count.")
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def get_total_pizzas_ordered(self, username):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = "SELECT total_pizzas_ordered FROM customers WHERE username = %s"
        cursor.execute(query, (username,))
        result = cursor.fetchone()
        
        if result:
            return result[0]  # Return the total pizzas ordered
        return 0  # If no customer found or no pizzas ordered
    
    def get_customer_id_by_username(self, username):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = "SELECT id FROM customers WHERE username = %s"
        cursor.execute(query, (username,))
        result = cursor.fetchone()
        
        if result:
            return result[0]  # Return the customer ID
        return None  # If no customer found
    
   
import mysql.connector
from mysql.connector import Error
import hashlib

class UserServices:
    def __init__(self, db):
        self.db = db
    
    def login(self, username, password):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "SELECT * FROM customers WHERE username = %s AND password = %s"
            
            # Hash the password before comparison
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            
            cursor.execute(query, (username, hashed_password))
            result = cursor.fetchone()
            
            if result:
                print("Login successful!")
                return result
            else:
                print("Login failed. Please check your username and password.")
                return None
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def register(self, name, gender, birthdate, phone_number, address, username, password, postal_code):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Check if the username already exists
            cursor.execute("SELECT username FROM customers WHERE username = %s", (username,))
            if cursor.fetchone():
                print("Username already exists. Please choose a different username.")
                return False

            # Hash the password before storing it
            hashed_password = hashlib.sha256(password.encode()).hexdigest()

            # Insert the new customer into the database
            query = """
                INSERT INTO customers (name, gender, birthdate, phone_number, address, username, password, postal_code) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (name, gender, birthdate, phone_number, address, username, hashed_password, postal_code))
            connection.commit()

            print(f"Customer {name} successfully registered!")
            return True

        except Error as e:
            print(f"Error: {e}")
            return False
        finally:
            cursor.close()
    
    def update_pizza_count(self, customer_id, number_of_pizzas):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "UPDATE customers SET total_pizzas_ordered = total_pizzas_ordered + %s WHERE id = %s"
            
            cursor.execute(query, (number_of_pizzas, customer_id))
            connection.commit()
            print(f"{number_of_pizzas} pizzas added to customer {customer_id}'s order count.")
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def get_total_pizzas_ordered(self, username):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = "SELECT total_pizzas_ordered FROM customers WHERE username = %s"
        cursor.execute(query, (username,))
        result = cursor.fetchone()
        
        if result:
            return result[0]  # Return the total pizzas ordered
        return 0  # If no customer found or no pizzas ordered
    
    def get_customer_id_by_username(self, username):
        connection = self.db.get_connection()
        cursor = connection.cursor()
        
        query = "SELECT id FROM customers WHERE username = %s"
        cursor.execute(query, (username,))
        result = cursor.fetchone()
        
        if result:
            return result[0]  # Return the customer ID
        return None  # If no customer found
    
   
