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
 
    def test_group_orders_for_delivery(self):
        # Test with a postal code that has pending orders
            postal_code = "6224"
            print(f"Testing order grouping for postal code: {postal_code}")
            self.delivery_service.group_orders_for_delivery(postal_code)

    def test_delivery_person_assignment(self):
        delivery_id = 1
        print(f'Testing personel assignment for delivery_id: {delivery_id}')
        self.delivery_service.assign_delivery_person(delivery_id)

    def test_availability_update(self):
        self.delivery_service.update_availability_of_personnel()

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
        
        # Place 3 orders in the span of 3 minutes
        pizza_ids = [1]  
        drink_ids = []  
        dessert_ids = []  
        self.order_service.place_order(customer_id, pizza_ids, drink_ids, dessert_ids, discount_code = "")

        # Getting the details of the order just placed byt the customer:
        last_order_details = self.order_service.get_last_order_details(customer_id)
        if last_order_details:
            print("Last Order Details:", last_order_details)
        else:
            print("No last order found for the customer.")

        pizza_ids = [2]
        drink_ids = []
        dessert_ids = []
        self.order_service.place_order(customer_id, pizza_ids, drink_ids, dessert_ids, discount_code = "")
        
        pizza_ids = [3]
        drink_ids = []
        dessert_ids = []
        self.order_service.place_order(customer_id, pizza_ids, drink_ids, dessert_ids, discount_code = "")

# Main execution
if __name__ == "__main__":
    test_service = TestCustomerService()
    # test_service.prepare_data_for_tests()
    # test_service.test_group_orders_for_delivery()
    # test_service.test_delivery_person_assignment()
    # test_service.test_availability_update()
