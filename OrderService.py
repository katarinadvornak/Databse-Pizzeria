from datetime import datetime, timedelta
from mysql.connector import Error

class OrderService:
    def __init__(self, db):
        self.db = db

    def place_order(self, customer_id, pizza_ids, quantities, drink_ids=None, dessert_ids=None, discount_code=None):
        try:
            cursor = self.db.get_connection().cursor()
            total_amount = 0
            discount = 0
            
            # Calculate total amount for pizzas
            for pizza_id in pizza_ids:
                query = "SELECT price FROM pizza WHERE id = %s"
                cursor.execute(query, (pizza_id,))
                price = cursor.fetchone()
                if price:
                    total_amount += price[0] * quantities[pizza_ids.index(pizza_id)]  # Multiply by quantity

            # Calculate total amount for drinks
            if drink_ids:
                for drink_id in drink_ids:
                    query = "SELECT price FROM drinks WHERE id = %s"  # Assuming a drinks table exists
                    cursor.execute(query, (drink_id,))
                    price = cursor.fetchone()
                    if price:
                        total_amount += price[0]  # Assume 1 of each drink

            # Calculate total amount for desserts
            if dessert_ids:
                for dessert_id in dessert_ids:
                    query = "SELECT price FROM desserts WHERE id = %s"  # Assuming a desserts table exists
                    cursor.execute(query, (dessert_id,))
                    price = cursor.fetchone()
                    if price:
                        total_amount += price[0]  # Assume 1 of each dessert

            # Check the number of pizzas ordered
            cursor.execute("SELECT total_pizzas_ordered FROM customers WHERE id = %s", (customer_id,))
            total_pizzas_ordered = cursor.fetchone()[0]

            # Apply a 10% discount if more than 10 pizzas have been ordered
            if total_pizzas_ordered > 10:
                discount = 10  # 10% discount
                total_amount -= (total_amount * discount / 100)

            # Check and apply discount code
            if discount_code:
                discount_query = "SELECT value FROM discount_codes WHERE code = %s AND used = FALSE"
                cursor.execute(discount_query, (discount_code,))
                discount_value = cursor.fetchone()
                if discount_value:
                    total_amount -= (total_amount * discount_value[0] / 100)

                    # Mark discount code as used
                    update_discount_query = "UPDATE discount_codes SET used = TRUE WHERE code = %s"
                    cursor.execute(update_discount_query, (discount_code,))

            # Insert the order
            status = 'Pending'
            placed_time = datetime.now()
            estimated_delivery_time = placed_time + timedelta(minutes=30)  # Example: 30 minutes from now
            order_query = """INSERT INTO orders (customer_id, total_price, placed_time, status, estimated_delivery_time) 
                             VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(order_query, (customer_id, total_amount, placed_time, status, estimated_delivery_time))
            order_id = cursor.lastrowid

            # Insert order items (pizzas)
            for pizza_id, quantity in zip(pizza_ids, quantities):
                order_item_query = """INSERT INTO order_items (order_id, item_type, item_id, quantity, price) 
                                      VALUES (%s, %s, %s, %s, %s)"""
                cursor.execute(order_item_query, (order_id, 'pizza', pizza_id, quantity, total_amount))

            # Insert order items (drinks)
            if drink_ids:
                for drink_id in drink_ids:
                    order_item_query = """INSERT INTO order_items (order_id, item_type, item_id, quantity, price) 
                                          VALUES (%s, %s, %s, %s, %s)"""
                    cursor.execute(order_item_query, (order_id, 'drink', drink_id, 1, total_amount))  # Assuming 1 of each drink

            # Insert order items (desserts)
            if dessert_ids:
                for dessert_id in dessert_ids:
                    order_item_query = """INSERT INTO order_items (order_id, item_type, item_id, quantity, price) 
                                          VALUES (%s, %s, %s, %s, %s)"""
                    cursor.execute(order_item_query, (order_id, 'dessert', dessert_id, 1, total_amount))  # Assuming 1 of each dessert

            # Update total pizzas ordered for the customer
            update_query = "UPDATE customers SET total_pizzas_ordered = total_pizzas_ordered + %s WHERE id = %s"
            cursor.execute(update_query, (sum(quantities), customer_id))

            # Birthday Offer Check
            birthday_offer_query = "SELECT birthdate FROM customers WHERE id = %s"
            cursor.execute(birthday_offer_query, (customer_id,))
            birthdate = cursor.fetchone()
            if birthdate and birthdate[0].date() == datetime.now().date():
                print("Happy Birthday! You get a free pizza and drink!")

            self.db.get_connection().commit()
            print(f"Order {order_id} placed successfully with total amount: {total_amount} after discount: {discount}%.")
            return order_id
        except Error as e:
            print(f"Error: {e}")
            self.db.get_connection().rollback()
        finally:
            cursor.close()

    def order_confirmation(self, order_id):
        try:
            cursor = self.db.get_connection().cursor()
            query = """SELECT o.id, o.total_price, o.status, o.placed_time, o.estimated_delivery_time, c.name 
                       FROM orders o JOIN customers c ON o.customer_id = c.id WHERE o.id = %s"""
            cursor.execute(query, (order_id,))
            order_details = cursor.fetchone()
            if order_details:
                print(f"Order Confirmation: {order_details}")
            else:
                print("Order not found.")
        except Error as e:
            print(f"Error: {e}")
        finally:
            cursor.close()

  


