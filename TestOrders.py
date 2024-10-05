from Database import Database
from DeliveryServices import DeliveryServices
from UserServices import UserServices
from DiscountServices import DiscountServices
from OrderServices import OrderServices
from datetime import datetime

class TestCustomerService:
    def __init__(self):
        self.db = Database()
        self.user_service = UserServices(self.db)
        self.discount_service = DiscountServices(self.db)
        self.order_service = OrderServices(self.db, self.discount_service)
        self.delivery_service = DeliveryServices(self.db)

    def print_undispatched_pizzas(self):
        # Step 1: Fetch the undispatched pizzas
        undispatched_pizzas = self.order_service.get_undispatched_pizzas()
        # Step 2: Print the data
        if undispatched_pizzas:
            print("Undispatched Pizzas:")
            for pizza in undispatched_pizzas:
                print(f"Order ID: {pizza['order_id']}, Pizza Name: {pizza['pizza_name']}, "
                f"Quantity: {pizza['quantity']}, Placed Time: {pizza['placed_time']}, "
                f"Status: {pizza['status']}")
        else:
            print("No undispatched pizzas found.")

    def prepare_data_for_tests(self):
        # Register a new customer
        # self.user_service.register(
        #     name="Iga Swiatek",
        #     gender="Female",
        #     birthdate="2001-05-31",
        #     phone_number="48123456789",
        #     address="Number 1 Street, Maastricht 6224DD, The Netherlands",
        #     username="1ga",
        #     password="queenofparis",
        #     postal_code="6224"
        # )

        # Get customer ID based on username
        customer_id = self.user_service.get_customer_id_by_username("1ga")
        print("Fetched Customer ID:", customer_id)
        

# Main execution
if __name__ == "__main__":
    test_service = TestCustomerService()
    # test_service.prepare_data_for_tests()
    test_service.print_undispatched_pizzas()
