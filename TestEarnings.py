from Database import Database
from ReportServices import ReportService
import datetime 

class TestEarningsReportService:
    def __init__(self):
        # Initialize the database and the ReportService
        self.db = Database()  # Assumes Database is correctly set up for connections
        self.report_service = ReportService(self.db)  # Initialize the report service with the database

    def test_generate_earnings_report(self):
        """
        Test generating an earnings report for a specific date range with filters.
        """
        # Define test input parameters
        start_date = datetime.datetime(2024, 9, 1, 0, 0, 0)  # Use the correct datetime class
        end_date = datetime.datetime(2024, 9, 30, 23, 59, 59)  # Full date range for the month
        region = None  
        gender = 'Male'      # Example: male customers filter
        age_range = None 

        # Generate the earnings report
        report = self.report_service.generate_earnings_report(start_date, end_date, region, gender, age_range)

        # Print the report results
        print("Earnings Report Generated:")
        print(f"Total Earnings: {report['total_earnings']}")
        print(f"Total Orders: {report['total_orders']}")
        print(f"Date Range: {report['date_range']}")
        print(f"Applied Filters: {report['applied_filters']}")

    def test_generate_monthly_report(self):
        """
        Test generating a monthly earnings report.
        """
        # Define the test input parameters for the monthly report
        year = 2024
        month = 10 
        region = None
        gender = None
        age_range = (20,25)

        # Generate the monthly earnings report
        report = self.report_service.generate_monthly_report(year, month, region, gender, age_range)

        # Print the report results
        print("Monthly Earnings Report Generated:")
        print(f"Total Earnings: {report['total_earnings']}")
        print(f"Total Orders: {report['total_orders']}")
        print(f"Date Range: {report['date_range']}")
        print(f"Applied Filters: {report['applied_filters']}")

        


# Main execution
if __name__ == "__main__":
    test_service = TestEarningsReportService()

    # Test generating the earnings report for a specific date range
    # test_service.test_generate_earnings_report()

    # Test generating a monthly earnings report
    test_service.test_generate_monthly_report()
