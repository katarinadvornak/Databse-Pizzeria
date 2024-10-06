import inquirer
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

def main_menu():
    """Displays the main menu using Inquirer and handles user choices."""
    choices = [
        'Login',
        'Register',
        'View Menu',
        'Place Order',
        'View My Order',
        'Generate Earnings Report',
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

    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        cursor.close()



def place_order(customer_id):
    """Place an order using Inquirer."""
    # Simulating available pizzas
    pizza_choices = [
        {'name': 'Margherita'},
        {'name': 'Pepperoni'},
        {'name': 'BBQ Chicken'}
    ]
    
    pizza_question = [
        inquirer.Checkbox('pizzas', message="Select pizzas to order", choices=[p['name'] for p in pizza_choices])
    ]
    
    answers = inquirer.prompt(pizza_question)
    
    # Simulate drink and dessert choices
    drink_question = [
        inquirer.List('drink', message="Select a drink", choices=['Coke', 'Sprite', 'Water'])
    ]
    dessert_question = [
        inquirer.List('dessert', message="Select a dessert", choices=['Brownie', 'Ice Cream'])
    ]
    
    drink_answer = inquirer.prompt(drink_question)
    dessert_answer = inquirer.prompt(dessert_question)
    
    # Placing the order
    order_service.place_order(customer_id, answers['pizzas'], [drink_answer['drink']], [dessert_answer['dessert']])

def generate_report():
    """Generate an earnings report for a specific month and year with optional filters."""
   
    # Use inquirer prompts for month and year
    month_year_questions = [
        inquirer.Text('month', message="Enter the month (MM):"),
        inquirer.Text('year', message="Enter the year (YYYY):")
    ]
    month_year_answers = inquirer.prompt(month_year_questions)
    
    # Convert month and year to integers
    month = int(month_year_answers['month'])
    year = int(month_year_answers['year'])

    # Optional filters for region, gender, and age group for monthly reports
    filter_questions = [
        inquirer.Text('region', message="Filter by region (postal code or leave blank for no filter):", default=''),
        inquirer.Text('gender', message="Filter by gender (Male, Female, Other or leave blank for no filter):", default='')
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
            inquirer.Text('min_age', message="Enter minimum age:"),
            inquirer.Text('max_age', message="Enter maximum age:")
        ]
        age_answers = inquirer.prompt(age_questions)
        age_range = (age_answers['min_age'], age_answers['max_age'])
    else:
        age_range = None
    
    #   Call the report service for a monthly report with filters    
    print("Calling generate_monthly_report...")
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



if __name__ == '__main__':
    while True:
        choice = main_menu()
        
        if choice == 'Login':
            user = login()
            if user:
                print("Logged in successfully.")
            else:
                print("Login failed.")
        
        elif choice == 'Register':
            if register():
                print("Registration successful.")
        
        elif choice == 'View Menu':
            view_menu()
        
        elif choice == 'Place Order':
            customer_id = 1  # Replace with actual customer ID after login
            place_order(customer_id)
        
        elif choice == 'View My Order':
            order_service.view_order(1)  # Replace with actual order ID
        
        elif choice == 'Generate Earnings Report':
            generate_report()
        
        elif choice == 'Exit':
            break
