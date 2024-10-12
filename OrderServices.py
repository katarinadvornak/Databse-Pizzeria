import datetime
import mysql.connector
from mysql.connector import Error
from collections import Counter

from DiscountServices import DiscountServices

class OrderServices:
    def __init__(self, db, discount_service):
        self.db = db
        self.discount_service = discount_service


    def place_order(self, customer_id, pizza_ids, drink_ids, dessert_ids, discount_code=None):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            if not pizza_ids:
                print("Order has to include at least one pizza. Order not placed.")
                return
            # Calculate total price
            total_price = 0.0
            # Fetch pizza prices
            for pizza_id in pizza_ids:
                cursor.execute("SELECT base_price FROM pizzas WHERE id = %s", (pizza_id,))
                price = cursor.fetchone()
                if price:
                    total_price += price[0]  

            # Fetch drink prices
            for drink_id in drink_ids:
                cursor.execute("SELECT price FROM drinks WHERE id = %s", (drink_id,))
                price = cursor.fetchone()
                if price:
                    total_price += price[0]

            # Fetch dessert prices
            for dessert_id in dessert_ids:
                cursor.execute("SELECT price FROM desserts WHERE id = %s", (dessert_id,))
                price = cursor.fetchone()
                if price:
                    total_price += price[0]

            # Check for discounts:
            discount_percentage = 0

            # Apply discount for 10 pizzas ordered
            discount_percentage += self.discount_service.discount_10pizzas(customer_id)

            # Apply discount code if provided
            if discount_code:
                discount = self.discount_service.validate_discount_code(discount_code)
                if discount:
                    discount_id, discount_percentage_code = discount
                    discount_percentage += discount_percentage_code  # Add to any other discounts

                    # Mark discount code as redeemed after successful order
                    self.discount_service.redeem_discount_code(discount_id)

            # Calculate the final total price after discounts
            if discount_percentage > 0:
                discount_amount = total_price * (discount_percentage / 100)
                total_price -= discount_amount

            # Insert order into orders table
            placed_time = datetime.datetime.now()
            estimated_delivery_time = placed_time + datetime.timedelta(minutes=30)  # Example: 30 minutes later
            cursor.execute("""
                INSERT INTO orders (placed_time, status, estimated_delivery_time, total_price, customer_id)
                VALUES (%s, %s, %s, %s, %s)
            """, (placed_time, 'Pending', estimated_delivery_time, total_price, customer_id))

            order_id = cursor.lastrowid  # Get the ID of the newly created order

            # Insert order items
            # Group pizzas by ID and count the quantities

            pizza_count = Counter(pizza_ids)
            drink_count = Counter(drink_ids) if drink_ids else {}
            dessert_count = Counter(dessert_ids) if dessert_ids else {}

            # Insert pizzas to order items
            for pizza_id, quantity in pizza_count.items():
                cursor.execute("SELECT final_price FROM pizzas WHERE id = %s", (pizza_id,))
                pizza = cursor.fetchone()
                    
                if pizza:
                    pizza_price = pizza[0]
                    print(f"Inserting pizza {pizza_id}, quantity {quantity}, price {pizza_price * quantity}")
                    cursor.execute("""
                        INSERT INTO order_items (order_id, item_type, item_id, quantity, price)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (order_id, 'pizza', pizza_id, quantity, pizza_price * quantity))  
                    # Increment the pizza count in the customers table
                    cursor.execute("""
                        UPDATE customers 
                        SET total_pizzas_ordered = total_pizzas_ordered + %s 
                        WHERE id = %s
                    """, (quantity, customer_id))

            # Insert drinks to order items
            for drink_id, quantity in drink_count.items():
                cursor.execute("SELECT price FROM drinks WHERE id = %s", (drink_id,))
                drink = cursor.fetchone()
                    
                if drink:
                    drink_price = drink[0]
                    cursor.execute("""
                        INSERT INTO order_items (order_id, item_type, item_id, quantity, price)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (order_id, 'drink', drink_id, quantity, drink_price * quantity))  

            # Insert desserts to order items
            for dessert_id, quantity in dessert_count.items():
                cursor.execute("SELECT price FROM desserts WHERE id = %s", (dessert_id,))
                dessert = cursor.fetchone()
                    
                if dessert:
                    dessert_price = dessert[0]
                    cursor.execute("""
                        INSERT INTO order_items (order_id, item_type, item_id, quantity, price)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (order_id, 'dessert', dessert_id, quantity, dessert_price * quantity))  

            # Commit changes
            connection.commit()
            print("Order placed successfully!")
        
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def update_order_status(self, order_id, new_status):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "UPDATE orders SET status = %s WHERE id = %s"
            
            cursor.execute(query, (new_status, order_id))
            connection.commit()
            print(f"Order {order_id} status updated to {new_status}.")
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def get_order_status(self, order_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Query to fetch the current status of the order
            query = "SELECT status FROM orders WHERE id = %s"
            cursor.execute(query, (order_id,))
            result = cursor.fetchone()

            if result:
                # Return the order status
                return result[0]  # The first element in the tuple is the status
            else:
                print("Order not found.")
                return None

        except Error as e:
            print(f"Error: {e}")
            return None

        finally:
            cursor.close()

    def get_estimated_delivery_time(self, order_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Query to fetch the current status of the order
            query = "SELECT estimated_delivery_time FROM orders WHERE id = %s"
            cursor.execute(query, (order_id,))
            result = cursor.fetchone()

            if result:
                # Return the order status
                return result[0]  # The first element in the tuple is the status
            else:
                print("Order not found.")
                return None

        except Error as e:
            print(f"Error: {e}")
            return None

        finally:
            cursor.close()

    def get_order_details(self, order_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Fetch the order details including customer name and total price
            query = """
                SELECT o.id, o.placed_time, o.status, o.total_price, c.name, o.estimated_delivery_time, o.cancellation_allowed_until
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                WHERE o.id = %s
            """
            cursor.execute(query, (order_id,))
            order_details = cursor.fetchone()

            if not order_details:
                print("Order not found.")
                return None

            # Fetch the order items (pizzas, drinks, desserts) with their names and prices
            item_query = """
                SELECT oi.item_type, oi.quantity, oi.price,
                CASE
                    WHEN oi.item_type = 'pizza' THEN p.name
                    WHEN oi.item_type = 'drink' THEN d.name
                    WHEN oi.item_type = 'dessert' THEN ds.name
                END AS item_name
                FROM order_items oi
                LEFT JOIN pizzas p ON oi.item_id = p.id AND oi.item_type = 'pizza'
                LEFT JOIN drinks d ON oi.item_id = d.id AND oi.item_type = 'drink'
                LEFT JOIN desserts ds ON oi.item_id = ds.id AND oi.item_type = 'dessert'
                WHERE oi.order_id = %s
            """
            cursor.execute(item_query, (order_id,))
            order_items = cursor.fetchall()

    
            # Structure the response
            order_data = {
                "order_id": order_details[0],
                "placed_time": order_details[1],
                "status": order_details[2],
                "total_price": order_details[3],
                "customer_name": order_details[4],
                "estimated_delivery_time": order_details[5],
                "cancellation_allowed_until": order_details[6],
                "items": []
            }

            # Add order items to the response
            for item in order_items:
                item_type = item[0]
                quantity = item[1]
                price = item[2]
                item_name = item[3]
                order_data["items"].append({
                    "item_type": item_type,
                    "item_name": item_name,
                    "quantity": quantity,
                    "price": price
                })

            return order_data

        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()


    def get_customer_orders(self, customer_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()
            query = "SELECT * FROM orders WHERE customer_id = %s"
            cursor.execute(query, (customer_id,))
            orders = cursor.fetchall()

            return orders  # Return list of orders for the customer
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def get_last_order_details(self, customer_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Query to get the last order for the customer
            query = """
                SELECT id FROM orders 
                WHERE customer_id = %s 
                ORDER BY placed_time DESC 
                LIMIT 1
            """
            cursor.execute(query, (customer_id,))
            last_order = cursor.fetchone()

            if not last_order:
                print("No orders found for this customer.")
                return None

            last_order_id = last_order[0]  # Extract the last order ID
            return self.get_order_details(last_order_id)  # Fetch and return details of the last order

        except Error as e:
            print(f"Error: {e}")
            return None

        finally:
            cursor.close()

    def cancel_order(self, order_id):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Check the placed time to see if cancellation is allowed
            cursor.execute("SELECT placed_time FROM orders WHERE id = %s", (order_id,))
            order_time = cursor.fetchone()

            if order_time:
                placed_time = order_time[0]
                current_time = datetime.datetime.now()

                # Allow cancellation if within 5 minutes
                if (current_time - placed_time).total_seconds() < 300:
                    cursor.execute("DELETE FROM order_items WHERE order_id = %s", (order_id,))
                    cursor.execute("DELETE FROM orders WHERE id = %s", (order_id,))
                    connection.commit()
                    print(f"Order {order_id} has been cancelled.")
                else:
                    print("Cancellation time has expired.")
            else:
                print("Order not found.")
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

    def get_undispatched_pizzas(self):
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # Query to get all pizza items from orders that are not yet dispatched
            query = """
                SELECT o.id, oi.item_id, oi.quantity, p.name, o.placed_time, o.status
                FROM orders o
                JOIN order_items oi ON o.id = oi.order_id
                JOIN pizzas p ON oi.item_id = p.id
                WHERE o.status IN ('Pending') AND oi.item_type = 'pizza'
                ORDER BY o.placed_time ASC
            """
            cursor.execute(query)
            pizzas = cursor.fetchall()

            if pizzas:
                pizza_data = []
                for pizza in pizzas:
                    order_id = pizza[0]
                    pizza_id = pizza[1]
                    quantity = pizza[2]
                    pizza_name = pizza[3]
                    placed_time = pizza[4]
                    status = pizza[5]

                    pizza_data.append({
                        'order_id': order_id,
                        'pizza_id': pizza_id,
                        'pizza_name': pizza_name,
                        'quantity': quantity,
                        'placed_time': placed_time,
                        'status': status
                    })
                return pizza_data
            else:
                print("No undispatched pizzas found.")
                return None

        except Error as e:
            print(f"Error: {e}")
            return None

        finally:
            cursor.close()

