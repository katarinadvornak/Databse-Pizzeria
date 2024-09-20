import mysql.connector
from mysql.connector import Error
import hashlib

class Database:
    def __init__(self):
        self.connection = mysql.connector.connect(
            host='localhost',
            database='pizzeria',  
            user='katarinadvornak',  
            password='Katarina12'  
        )
        
    def get_connection(self):
        return self.connection