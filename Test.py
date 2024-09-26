from Database import Database
from UserServices import UserServices
from DiscountServices import DiscountServices
from datetime import datetime

class TestCustomerService:
    def __init__(self):
        self.db = Database()
        self.user_service = UserServices(self.db)
        self.discount_service = DiscountServices(self.db)

    def run_tests(self):
        # # Step 1: Register a new customer
        # self.user_service.register(
        #     name="Janko Hrasko",
        #     gender="Male",
        #     birthdate="2000-09-07",
        #     phone_number="0949709333",
        #     address="Funny Street 1, Maastricht 6221CW, The Netherlands",
        #     username="janko",
        #     password="password"
        # )
        # print("Customer registered successfully.")

        # # Step 2: Customer login
        # if self.user_service.login(username="john_doe", password="password123"):
        #     print("Login successful!")
        # else:
        #     print("Login failed!")

        # # Step 3: Get customer ID based on username
        # fetched_customer_id = self.user_service.get_customer_id_by_username("john_doe")
        # print("Fetched Customer ID:", fetched_customer_id)


        #TEST DISCOUNTS - from here on not debugged
        # Step 1: Create a discount code
        self.discount_service.create_discount_code("FREE10", "2025-12-31", 10)

        # Step 2: Validate the discount code
        discount_info = self.discount_service.validate_discount_code("FREE10")
        if discount_info:
            discount_id, percentage = discount_info
            print(f"Discount ID: {discount_id}, Percentage: {percentage}")

            # Step 3: Redeem the discount code
            self.discount_service.redeem_discount_code(discount_id)

          # Step 4: Check birthday offer
        customer_id = 1  # Use a valid customer ID for testing
        if self.discount_service.check_birthday_offer(customer_id):  # Use customer_id here
            print("Customer is eligible for a free pizza and drink on their birthday!")
        else:
            print("No birthday offer available.")

        # Step 5: Check discount eligibility after ordering pizzas
        discount = self.discount_service.discount_10pizzas(customer_id)
        if discount:
            print(f"Discount of {discount}% applied.")
        


# Main execution
if __name__ == "__main__":
    test_service = TestCustomerService()
    test_service.run_tests()