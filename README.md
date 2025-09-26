# Pizzeria Ordering System  

This repository contains a **database and ordering system** developed as part of the **Databases course at Maastricht University**.  
The project models a real-world pizzeria, allowing customers to place orders, apply discounts, and manage delivery information.  

## Features
- Relational database design (MySQL)
- Customer registration and login
- Pizza ordering and order tracking
- Discount and promotions handling
- Delivery management

## Technologies
- **MySQL** – database management  
- **Python** – application logic and user interaction  

### How to export the pizzeria database:
1. User exporting:
mysqldump -u your_username -p pizzeria > pizzeria_dump.sql

2. User downloading:
mysql -u your_username -p pizzeria < pizzeria_dump.sql
