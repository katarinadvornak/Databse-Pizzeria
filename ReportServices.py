import datetime
from mysql.connector import Error

class ReportService:
    def __init__(self, db):
        self.db = db

    def generate_earnings_report(self, start_date, end_date, region=None, gender=None, age_range=None):
        """
        Generate earnings report for the given date range, with optional filters on region, gender, and age range.

        Parameters:
            - start_date: The start date for the report (YYYY-MM-DD).
            - end_date: The end date for the report (YYYY-MM-DD).
            - region: Optional filter on postal code or city (str).
            - gender: Optional filter on gender (M/F).
            - age_range: Optional filter on age range (tuple), e.g., (25, 40).

        Returns:
            - A dictionary containing total earnings and total number of orders.
        """
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            # base query for monthly earnings
            query = """
                SELECT SUM(o.total_price) AS total_earnings, COUNT(o.id) AS total_orders
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                WHERE o.placed_time BETWEEN %s AND %s
            """
            filters = [start_date, end_date]

            # Region filter 
            if region:
                query += " AND (c.postal_code = %s)"
                filters.append(region)
    

            # gender filter
            if gender:
                query += " AND c.gender = %s"
                filters.append(gender)

            # Add age range filter
            if age_range:
                min_age, max_age = age_range
                current_year = datetime.datetime.now().year
                min_birth_year = current_year - max_age
                max_birth_year = current_year - min_age
                query += " AND YEAR(c.birthdate) BETWEEN %s AND %s"
                filters.append(min_birth_year)
                filters.append(max_birth_year)

            # Execute the query
            cursor.execute(query, tuple(filters))
            result = cursor.fetchone()

            report_data = {
                'total_earnings': 0,
                'total_orders': 0,
                'date_range': f"{start_date} to {end_date}",
                'applied_filters': {}
            }

            if gender:
                report_data['applied_filters']['gender'] = gender
            if region:
                report_data['applied_filters']['region'] = region
            if age_range:
                report_data['applied_filters']['age_range'] = f"{min_age} to {max_age}"
            
            if result:
                total_earnings, total_orders = result
                report_data['total_earnings'] = total_earnings if total_earnings else 0
                report_data['total_orders'] = total_orders if total_orders else 0

        
            return report_data

        except Error as e:
            print(f"Error: {e}")
            return None

        finally:
            cursor.close()

    def generate_monthly_report(self, year, month, region=None, gender=None, age_range=None):
        """
        Generate a monthly earnings report for a specific year and month.

        Parameters:
            - year: The year for the report (e.g., 2024).
            - month: The month for the report (1 to 12).
            - region: Optional filter on postal code or city (str).
            - gender: Optional filter on gender (M/F).
            - age_range: Optional filter on age range (tuple), e.g., (25, 40).

        Returns:
            - A dictionary containing total earnings and total number of orders for the month.
        """
        # Calculate the first and last day of the month
        start_date = datetime.date(year, month, 1)
        if month == 12:
            end_date = datetime.date(year + 1, 1, 1) - datetime.timedelta(days=1)
        else:
            end_date = datetime.date(year, month + 1, 1) - datetime.timedelta(days=1)

        # Call the main report generation method with the date range
        return self.generate_earnings_report(start_date, end_date, region, gender, age_range)
