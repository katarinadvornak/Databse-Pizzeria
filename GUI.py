import inquirer
from DeliveryServices import DeliveryServices
from UserServices import UserServices
from Database import Database
from OrderServices import OrderServices
from ReportServices import ReportService
from DiscountServices import DiscountServices
import datetime

# Initialize database connection (replace with actual connection object)
db_connection = Database()

# Initialize service classes
user_service = UserServices(db_connection)
order_service = OrderServices(db_connection, DiscountServices(db_connection))
discount_service = DiscountServices(db_connection)
report_service = ReportService(db_connection)
delivery_service = DeliveryServices(db_connection)

username = ""
STAFF_PASSWORD = "KajaJagoda"

def first_menu():
    "Displays the opening menu."
    choices = [
        'View Menu',
        'Login',
        'Register',
        'Login for Employees',
        'Exit'
    ]

    questions = [
        inquirer.List('menu', message="Select an option", choices=choices)
    ]

    answers = inquirer.prompt(questions)
    return answers['menu']


def main_menu():
    """Displays the main menu using Inquirer and handles user choices."""
    choices = [
        'View Menu',
        'Place Order',
        'View My Order',
        'Cancel My Order',
        'Exit'
    ]
    
    questions = [
        inquirer.List('menu', message="Select an option", choices=choices)
    ]
    
    answers = inquirer.prompt(questions)
    return answers['menu']

def staff_menu():
    """Displays menu for the staff."""

    choices = [
        'Generate Earnings Report',
        'Display Pending Pizzas',
        'Group Orders for Delivery',
        'Update Personel Availability',
        'Update Delivery Status',
        'Exit'
    ]
    
    questions = [
        inquirer.List('menu', message="Select an option", choices=choices)
    ]
    
    answers = inquirer.prompt(questions)
    return answers['menu']

def login():
    """Login prompt using Inquirer."""
    questions = [
        inquirer.Text('username', message="Enter your username"),
        inquirer.Password('password', message="Enter your password")
    ]
    
    answers = inquirer.prompt(questions)
    global username
    username = answers['username']
    return user_service.login(answers['username'], answers['password'])

def register():
    """Registration form using Inquirer."""
    questions = [
        inquirer.Text('name', message="Enter your name"),
        inquirer.List('gender', message="Select your gender", choices=['Male', 'Female', 'Other']),
        inquirer.Text('birthdate', message="Enter your birthdate (YYYY-MM-DD)"),
        inquirer.Text('phone_number', message="Enter your phone number"),
        inquirer.Text('address', message="Enter your address"),
        inquirer.Text('username', message="Create a username"),
        inquirer.Password('password', message="Create a password"),
        inquirer.Text('postal_code', message="Enter your postal code")
    ]
    
    answers = inquirer.prompt(questions)
    return user_service.register(
        answers['name'], answers['gender'], answers['birthdate'],
        answers['phone_number'], answers['address'], answers['username'],
        answers['password'], answers['postal_code']
    )

def view_menu():
    """Fetch and display pizzas, drinks, and desserts from the database."""
    try:
        # Establish connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()

        # Fetch pizzas and their prices
        pizza_query = """
            SELECT p.id, p.name, p.base_price, GROUP_CONCAT(i.name) AS ingredients, p.is_vegetarian, p.is_vegan
            FROM pizzas p
            JOIN pizza_ingredients pi ON p.id = pi.pizza_id
            JOIN ingredients i ON pi.ingredient_id = i.id
            GROUP BY p.id;
        """
        cursor.execute(pizza_query)
        pizzas = cursor.fetchall()

        print("\nAvailable Pizzas:")
        for pizza in pizzas:
            pizza_id, name, price, ingredients, is_vegetarian, is_vegan = pizza
            print(f"{name} - ${price:.2f}")
            print(f"  Ingredients: {ingredients}")
            print(f"  Vegetarian: {'Yes' if is_vegetarian else 'No'}")
            print(f"  Vegan: {'Yes' if is_vegan else 'No'}\n")

         # Fetch drinks
        drink_query = "SELECT name, price FROM drinks;"
        cursor.execute(drink_query)
        drinks = cursor.fetchall()

        print("\nAvailable Drinks:")
        for drink in drinks:
            name, price = drink
            print(f"{name} - ${price:.2f}")

        # Fetch desserts
        dessert_query = "SELECT name, price FROM desserts;"
        cursor.execute(dessert_query)
        desserts = cursor.fetchall()

        print("\nAvailable Desserts:")
        for dessert in desserts:
            name, price = dessert
            print(f"{name} - ${price:.2f}")

    except Exception as err:
        print(f"Error: {err}")
    finally:
        cursor.close()

def place_order(customer_id):
    """Place an order using Inquirer."""
    try:
        # Establish a database connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()

        # Fetch available pizzas
        cursor.execute("SELECT id, name FROM pizzas")
        pizza_options = cursor.fetchall()
        pizza_choices = [f"{pizza[1]} (ID: {pizza[0]})" for pizza in pizza_options]

        # Allow selection of multiple pizzas
        pizza_question = [
            inquirer.Checkbox('pizzas', message="Select pizzas to order", choices=pizza_choices)
        ]
        pizza_answers = inquirer.prompt(pizza_question)

        # Get quantities for selected pizzas
        selected_pizzas = []
        for choice in pizza_answers['pizzas']:
            pizza_id = int(choice.split("ID: ")[1][:-1])
            quantity_question = [
                inquirer.Text(f'quantity_pizza_{pizza_id}', message=f"Enter quantity for {choice.split(' (')[0]}", default="1")
            ]
            quantity_answer = inquirer.prompt(quantity_question)
            quantity = int(quantity_answer[f'quantity_pizza_{pizza_id}'])
            selected_pizzas.extend([pizza_id] * quantity)  # Add the pizza_id 'quantity' times

        # Fetch available drinks
        cursor.execute("SELECT id, name FROM drinks")
        drink_options = cursor.fetchall()
        drink_choices = [f"{drink[1]} (ID: {drink[0]})" for drink in drink_options]

        # Allow selection of multiple drinks
        drink_question = [
            inquirer.Checkbox('drinks', message="Select drinks to order", choices=drink_choices)
        ]
        drink_answers = inquirer.prompt(drink_question)

        # Get quantities for selected drinks
        selected_drinks = []
        for choice in drink_answers['drinks']:
            drink_id = int(choice.split("ID: ")[1][:-1])
            quantity_question = [
                inquirer.Text(f'quantity_drink_{drink_id}', message=f"Enter quantity for {choice.split(' (')[0]}", default="1")
            ]
            quantity_answer = inquirer.prompt(quantity_question)
            quantity = int(quantity_answer[f'quantity_drink_{drink_id}'])
            selected_drinks.extend([drink_id] * quantity)  # Add the drink_id 'quantity' times

        # Fetch available desserts
        cursor.execute("SELECT id, name FROM desserts")
        dessert_options = cursor.fetchall()
        dessert_choices = [f"{dessert[1]} (ID: {dessert[0]})" for dessert in dessert_options]

        # Allow selection of multiple desserts
        dessert_question = [
            inquirer.Checkbox('desserts', message="Select desserts to order", choices=dessert_choices)
        ]
        dessert_answers = inquirer.prompt(dessert_question)
        
        # Get quantities for selected desserts
        selected_desserts = []
        for choice in dessert_answers['desserts']:
            dessert_id = int(choice.split("ID: ")[1][:-1])
            quantity_question = [
                inquirer.Text(f'quantity_dessert_{dessert_id}', message=f"Enter quantity for {choice.split(' (')[0]}", default="1")
            ]
            quantity_answer = inquirer.prompt(quantity_question)
            quantity = int(quantity_answer[f'quantity_dessert_{dessert_id}'])
            selected_desserts.extend([dessert_id] * quantity)  # Add the dessert_id 'quantity' times

        # Prompt for a discount code
        discount_code_question = [
            inquirer.Text('discount_code', message="Enter discount code (if any, or leave blank):", default='')
        ]
        discount_code_answer = inquirer.prompt(discount_code_question)
        discount_code = discount_code_answer['discount_code'] if discount_code_answer['discount_code'] else None

        # Place the order using the OrderServices
        order_service.place_order(
            customer_id=customer_id,
            pizza_ids=selected_pizzas,
            drink_ids=selected_drinks,
            dessert_ids=selected_desserts,
            discount_code=discount_code
        )

    except Exception as e:
        print(f"Error while placing order: {e}")
    finally:
        cursor.close()

def view_order(customer_id):
    try:
        # Establish a database connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()

        order_details = order_service.get_last_order_details(customer_id)

        if not order_details:
            return "No orders found for this customer."

        # Display order details
        print("Order details: ")
        print(f"Order ID: {order_details['order_id']}")
        print(f"Placed Time: {order_details['placed_time']}")
        print(f"Status: {order_details['status']}")
        print(f"Estimated Delivery Time: {order_details['estimated_delivery_time']}")
        print(f"Cancellation allowed until: {order_details['cancellation_allowed_until']}")
        print(f"Total Price: ${order_details['total_price']:.2f}")
        print(f"Customer Name: {order_details['customer_name']}")
        print("Items:")

        for item in order_details['items']:
            print(f"- {item['quantity']}x {item['item_name']} ({item['item_type']}) - ${item['price']:.2f}")

        return order_details

    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while fetching the order."

    finally:
        cursor.close()

def cancel_order(customer_id):
    try:
     # Establish a database connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()

        order_details = order_service.get_last_order_details(customer_id)

        if not order_details:
            return "No orders found for this customer."
        
        order_service.cancel_order(order_details['order_id'])
    
    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while fetching the order."

    finally:
        cursor.close()

def generate_report():
    """Generate an earnings report for a specific month and year with optional filters."""
   
    # Use inquirer prompts for month and year
    month_year_questions = [
        inquirer.Text('month', message="Enter the month (MM)"),
        inquirer.Text('year', message="Enter the year (YYYY)")
    ]
    month_year_answers = inquirer.prompt(month_year_questions)
    
    # Convert month and year to integers
    month = int(month_year_answers['month'])
    year = int(month_year_answers['year'])

    # Optional filters for region, gender, and age group for monthly reports
    filter_questions = [
        inquirer.Text('region', message="Filter by region (postal code or leave blank for no filter)", default=''),
        inquirer.Text('gender', message="Filter by gender (Male, Female, Other or leave blank for no filter)", default='')
    ]
    filter_answers = inquirer.prompt(filter_questions)
    region = filter_answers['region']
    gender = filter_answers['gender']

    # Ask if they want to filter by age group
    age_filter_question = [
        inquirer.Confirm('filter_by_age', message="Would you like to filter by age group?", default=False)
    ]
    filter_by_age = inquirer.prompt(age_filter_question)['filter_by_age']

    if filter_by_age:
        age_questions = [
            inquirer.Text('min_age', message="Enter minimum age"),
            inquirer.Text('max_age', message="Enter maximum age")
        ]
        age_answers = inquirer.prompt(age_questions)
        # Convert min_age and max_age to integers
        min_age = int(age_answers['min_age'])
        max_age = int(age_answers['max_age'])
        age_range = (min_age, max_age)
    else:
        age_range = None
    
    # Call the report service for a monthly report with filters
    report = report_service.generate_monthly_report(year, month, region, gender, age_range)
    # Display the report using inquirer
    if report:
        report_message = [
            f"Total Earnings: ${report['total_earnings']}",
            f"Total Orders: {report['total_orders']}"
        ]

        # Display applied filters if any
        if report['applied_filters']:
            report_message.append("Applied Filters:")
            for key, value in report['applied_filters'].items():
                report_message.append(f"  {key}: {value}")

        # Use inquirer to display the report
        inquirer.prompt([inquirer.List('report', message="Earnings Report", choices=report_message)])

    else:
        inquirer.prompt([inquirer.List('no_data', message="No data found for the specified month and filters.", choices=['OK'])])

def display_pending_pizzas():
    try:
     # Establish a database connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()

        # Retrieve the list of undispatched pizzas
        undispatched_pizzas = order_service.get_undispatched_pizzas()

        # Check if there are any undispatched pizzas
        if undispatched_pizzas:
            print("Pending Pizzas:")
            print("Order ID | Pizza ID | Pizza Name     | Quantity | Placed Time         | Status")
            print("--------------------------------------------------------------------------")
            for pizza in undispatched_pizzas:
                print(f"{pizza['order_id']:8} | {pizza['pizza_id']:8} | {pizza['pizza_name']:14} | {pizza['quantity']:8} | {pizza['placed_time']} | {pizza['status']}")
        else:
            print("No pending pizzas.")

    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while fetching the pizzas."

    finally:
        cursor.close()
    
def authenticate_staff():
    """Authenticates staff using a password."""
    questions = [
        inquirer.Password('password', message="Enter the staff password")
    ]
    answer = inquirer.prompt(questions)
    return answer['password'] == STAFF_PASSWORD

def group_orders_for_delivery():
    try:
        # Establish a database connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()
        # Fetch orders that can be grouped
        postal_code = inquirer.prompt([inquirer.Text('postal_code', message="Enter postal code to group orders:")])['postal_code']
        delivery_service.group_orders_for_delivery(postal_code)

    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while grouping the orders."

    finally:
        cursor.close()

def update_personel_availability():
    try:
        # Establish a database connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()
        delivery_service.update_availability_of_personnel()

    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while updating the availability of personel."

    finally:
        cursor.close()

def update_delivery_status():
    try:
        # Establish a database connection
        connection = db_connection.get_connection()
        cursor = connection.cursor()
        delivery_service.update_delivery_status()

    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while updating the availability of personel."

    finally:
        cursor.close()


if __name__ == '__main__':
    user_logged_in = False
    employee_logged_in = False

    while not (user_logged_in or employee_logged_in):
        choice = first_menu()
        if choice == 'Login':
            user = login()
            if user:
                print("Logged in successfully.")
                user_logged_in = True
            else:
                print("Login failed. Please try again.")
        elif choice == 'Register':
            if register():
                print("Registration successful.")
            else:
                print("Registration failed. Please try again.")
        elif choice == 'View Menu':
            view_menu()
        elif choice == 'Login for Employees':
            if authenticate_staff():
                print("Staff login successful.")
                employee_logged_in = True
            else:
                 print("Invalid password. Please try again.")

        elif choice == 'Exit':
            break

    while employee_logged_in:
        choice = staff_menu()
        if choice == 'Generate Earnings Report':
            generate_report()
        elif choice == 'Display Pending Pizzas':
            display_pending_pizzas()
        elif choice == 'Group Orders for Delivery':
            group_orders_for_delivery()
        elif choice == 'Update Personel Availability':
            update_personel_availability()
        elif choice == 'Update Delivery Status':
            update_delivery_status()
        elif choice == 'Exit':
            break

    while user_logged_in:
        choice = main_menu()

        if choice == 'View Menu':
            view_menu()
        
        elif choice == 'Place Order':
            customer_id = user_service.get_customer_id_by_username(username)
            place_order(customer_id)
        
        elif choice == 'View My Order':
            customer_id = user_service.get_customer_id_by_username(username)
            view_order(customer_id) 
        
        elif choice == 'Cancel My Order':
            customer_id = user_service.get_customer_id_by_username(username)
            cancel_order(customer_id)

        elif choice == 'Exit':
            break
