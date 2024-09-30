import datetime
import mysql.connector
from mysql.connector import Error

class DeliveryServices:
    def __init__(self, db):
        self.db = db

    def group_orders_for_delivery(self, postal_code):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Step 1: Fetch up to 3 pending orders for the given postal code that were placed in the last 3 minutes
            cursor.execute("""
                SELECT o.id 
                FROM orders o
                JOIN order_items oi ON o.id = oi.order_id
                WHERE o.status = 'Pending' 
                AND o.placed_time >= NOW() - INTERVAL 3 MINUTE
                AND o.customer_id IN (
                    SELECT id 
                    FROM customers 
                    WHERE postal_code = %s
                )
                GROUP BY o.id
                ORDER BY o.placed_time
                LIMIT 3
            """, (postal_code,))
            grouped_orders = cursor.fetchall()

            if not grouped_orders:
                print("No orders found for this postal code in the last 3 minutes.")
                return None

            # Step 2: Prepare to insert a new delivery record
            order_ids = [order[0] for order in grouped_orders]  # Extract order IDs
            delivery_time = datetime.datetime.now() + datetime.timedelta(minutes=30)  # Estimated delivery time

            # Insert the new delivery record with the first order ID
            cursor.execute("""
                INSERT INTO deliveries (order_id, second_order_id, third_order_id, delivery_time)
                VALUES (%s, %s, %s, %s)
            """, (order_ids[0], order_ids[1] if len(order_ids) > 1 else None, order_ids[2] if len(order_ids) > 2 else None, delivery_time))

            # Step 3: Update the order statuses to 'Out for Delivery'
            for order_id in order_ids:
                cursor.execute("""
                    UPDATE orders 
                    SET status = 'Out for Delivery'
                    WHERE id = %s
                """, (order_id,))

            connection.commit()
            print(f"Grouped delivery created for orders: {order_ids}.")

        except Error as e:
            print(f"Error: {e}")
            connection.rollback()  # Rollback in case of error

        finally:
            cursor.close()

    def find_delivery_person_for_delivery(self, delivery_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Step 1: Update the availability of delivery personnel
            self.update_availability_of_personnel()

            # Step 1: Get the order ID from the delivery
            cursor.execute("""
                SELECT o.customer_id 
                FROM deliveries d 
                JOIN orders o ON d.order_id = o.id 
                WHERE d.id = %s
            """, (delivery_id,))
            result = cursor.fetchone()

            if not result:
                print("Delivery not found.")
                return None

            customer_id = result[0]

            # Step 2: Get the customer's postal code
            cursor.execute("""
                SELECT postal_code 
                FROM customers 
                WHERE id = %s
            """, (customer_id,))
            postal_code = cursor.fetchone()

            if not postal_code:
                print("Customer not found.")
                return None

            postal_code = postal_code[0]  # Extract postal code
            
            # Step 3: Find one delivery person who can deliver in that area
            cursor.execute("""
                SELECT id 
                FROM delivery_persons 
                WHERE postal_code = %s AND is_available = TRUE
                LIMIT 1
            """, (postal_code,))
            delivery_person = cursor.fetchone()

            if not delivery_person:
                print(f"No available delivery persons for postal code: {postal_code}")
                return None

            # Step 4: Return the ID of the available delivery person
            return delivery_person[0]  # Return the ID of the delivery person

        except Error as e:
            print(f"Error: {e}")
            return None

        finally:
            cursor.close()

    def assign_delivery_person(self, delivery_id):
        # Step 1: Find a delivery person for the delivery
        delivery_person_id = self.find_delivery_person_for_delivery(delivery_id)

        if delivery_person_id is None:
            print("No delivery person available to assign.")
            return  # Exit if no delivery person is found

        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Get the current time and set the unavailable time
            current_time = datetime.datetime.now()
            unavailable_time = current_time + datetime.timedelta(minutes=30)

            # Update the delivery record with the delivery person ID
            cursor.execute("""
                UPDATE deliveries 
                SET delivery_person_id = %s 
                WHERE id = %s
            """, (delivery_person_id, delivery_id))

            # Update the delivery person as unavailable
            cursor.execute("""
                UPDATE delivery_persons 
                SET is_available = FALSE, last_delivery_time = %s 
                WHERE id = %s
            """, (unavailable_time, delivery_person_id))

            connection.commit()
            print(f"Delivery person {delivery_person_id} assigned to delivery {delivery_id}.")

        except Error as e:
            print(f"Error: {e}")

        finally:
            cursor.close()

    def update_availability_of_personnel(self):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Update delivery persons' availability if they have already delivered their last delivery
            cursor.execute("""
                UPDATE delivery_persons 
                SET is_available = TRUE 
                WHERE last_delivery_time < NOW() 
            """)
            
            connection.commit()
            print("Updated availability for delivery personnel.")

        except Error as e:
            print(f"Error: {e}")

        finally:
            cursor.close()

