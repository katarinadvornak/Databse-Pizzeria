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

                # Step 1: Fetch all pending orders for the given postal code
                cursor.execute("""
                    SELECT o.id, o.placed_time, SUM(oi.quantity) AS total_pizzas
                    FROM orders o
                    JOIN order_items oi ON o.id = oi.order_id
                    JOIN pizzas p ON oi.item_id = p.id  
                    WHERE oi.item_type = 'pizza'        
                    AND o.status = 'Pending' 
                    AND o.customer_id IN (
                        SELECT id 
                        FROM customers 
                        WHERE postal_code = %s
                    )
                    GROUP BY o.id
                    ORDER BY o.placed_time
                """, (postal_code,))
                
                all_orders = cursor.fetchall()

                if not all_orders:
                    print("No pending orders found for this postal code.")
                    return None

                # Step 2: Group orders within a 3-minute interval, starting from the first order
                order_ids = []
                total_pizzas = 0
                first_order_time = None

                for order in all_orders:
                    order_id, placed_time, pizza_count = order
                    
                    if not first_order_time:
                        # Set the first order's placed time as the start of the 3-minute window
                        first_order_time = placed_time

                    # Check if the order is within the 3-minute window
                    time_difference = (placed_time - first_order_time).total_seconds() / 60
                    if time_difference <= 3:
                        if pizza_count >= 3:
                            # If the current order has 3 or more pizzas, group it alone
                            order_ids = [order_id]
                            total_pizzas = pizza_count
                            break  # Stop as this order is grouped alone
                        elif total_pizzas + pizza_count <= 3:
                            # Add orders as long as the total pizzas do not exceed 3
                            order_ids.append(order_id)
                            total_pizzas += pizza_count
                        if total_pizzas >= 3:
                            break  # Stop if the total pizzas reach or exceed 3
                    else:
                        # Break if the next order is outside the 3-minute interval
                        break

                if not order_ids:
                    print("No valid orders found for grouping.")
                    return None

                # Step 3: Prepare to insert a new delivery record

                # Insert the new delivery record (up to 3 orders)
                cursor.execute("""
                    INSERT INTO deliveries (order_id, second_order_id, third_order_id)
                    VALUES (%s, %s, %s)
                """, (order_ids[0], order_ids[1] if len(order_ids) > 1 else None, 
                    order_ids[2] if len(order_ids) > 2 else None))

                # Step 4: Update the order statuses to 'Out for Delivery'
                for order_id in order_ids:
                    cursor.execute("""
                        UPDATE orders 
                        SET status = 'Prepared for Delivery'
                        WHERE id = %s
                    """, (order_id,))

                connection.commit()
                print(f"Grouped delivery created for orders: {order_ids} with a total of {total_pizzas} pizzas.")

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

            # Update the delivery time after assigning the delivery person
            delivery_time = datetime.datetime.now() + datetime.timedelta(minutes=30)  # Estimated delivery time

            cursor.execute("""UPDATE deliveries
                SET delivery_time = %s
                WHERE id = %s
            """, (delivery_time, delivery_id))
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

    def update_delivery_status(self):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
            UPDATE orders o
            JOIN deliveries d ON o.id IN (d.order_id, d.second_order_id, d.third_order_id)
            SET o.status = 'Delivered' 
            WHERE d.delivery_time <= NOW()
        """)

            connection.commit()
            print("Updated delivery and order statuses to 'Delivered'.")

        except Error as e:
            print(f"Error: {e}")

        finally:
            cursor.close()
