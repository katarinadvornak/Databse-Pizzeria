import mysql.connector
from mysql.connector import Error
import hashlib

class Database:
    def __init__(self):
        self.connection = mysql.connector.connect(
            host='localhost',
            database='pizzeria',  
            user='root',  
            # password='Katarina12'
            password='sunflower11'
        )
        
    def get_connection(self):
        return self.connection
    
    def close_connection(self):
        if self.connection.is_connected():
            self.connection.close()
            print("MySQL connection is closed")