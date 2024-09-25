import mysql.connector
from mysql.connector import Error
import hashlib
from datetime import datetime

class DiscountServices:
    def __init__(self, db):
            self.db = db

    def discount_10pizzas(self, customer_id):
            try:
                connection = self.db.get_connection()
                cursor = connection.cursor()
                query = "SELECT total_pizzas_ordered FROM customers WHERE id = %s"
                
                cursor.execute(query, (customer_id,))
                total_pizzas = cursor.fetchone()[0]
                
                discount = 0
                if total_pizzas % 10 == 0 and total_pizzas > 0:
                    discount = 10  # 10% discount
                    print(f"Customer {customer_id} is eligible for a {discount}% discount!")
                else:
                    print(f"Customer {customer_id} is not eligible for a discount.")
        
                return discount
            except Error as e:
                print(f"Error: {e}")
            finally:
                cursor.close()
            
        
    def validate_discount_code(self, code):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "SELECT id, expiration_date, used, percentage FROM discounts WHERE code = %s"
            cursor.execute(query, (code, ))
            result = cursor.fetchone()

            if result:
                discount_id, expiration_date, used, percentage = result
                today = datetime.now().date()
                if not used and today <= expiration_date:
                    print(f"Discount code '{code}' is valid. It offers a {percentage}% discount.")
                    return discount_id, percentage  # Return the discount ID and percentage
                else:
                    print("Discount code is invalid or already used.")
                    return None
            return None
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def redeem_discount_code(self, discount_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            update_query = "UPDATE discounts SET used = 1 WHERE id = %s"
            cursor.execute(update_query, (discount_id,))
            connection.commit()
            print("Discount code has been redeemed.")
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def check_birthday_offer(self, customer_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "SELECT birthdate FROM customers WHERE id = %s"
            cursor.execute(query, (customer_id,))
            result = cursor.fetchone()

            if result:
                birthday = result[0]
                today = datetime.now().date()
                if birthday.month == today.month and birthday.day == today.day:
                    print("Customer is eligible for a free pizza and drink on their birthday!")
                    return True
                else:
                    print("Today is not the customer's birthday.")
            return False
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def create_discount_code(self, code, expiration_date, percentage):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            insert_query = """INSERT INTO discounts (code, expiration_date, used, percentage)
                              VALUES (%s, %s, 0, %s)"""  # 'used' starts as 0
            cursor.execute(insert_query, (code, expiration_date, percentage))
            connection.commit()
            print("Discount code created successfully.")
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()


