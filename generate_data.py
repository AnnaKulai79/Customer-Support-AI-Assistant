import csv
import os
from datetime import datetime, timedelta
import random

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

tickets = [
    {"name": "Alice Johnson", "email": "alice.j@example.com", "msg": "My order #12345 has been delayed for 3 days. Where is it?"},
    {"name": "Ivan Petrenko", "email": "ivan.p@test.com", "msg": "I want a refund for my last order, the quality is very poor."},
    {"name": "Maria Sidorova", "email": "mariya@mail.com", "msg": "The product arrived damaged. What are the next steps?"},
    {"name": "John Doe", "email": "j.doe@gmail.com", "msg": "I cannot pay with my Visa card, an error occurs at checkout."},
    {"name": "Sergey Bondar", "email": "serg@net.com", "msg": "I need to change my shipping address for order #9988."},
    {"name": "Anna Smith", "email": "anna.s@domain.com", "msg": "Do you have this dress available in blue?"},
    {"name": "Dmitry Kravchenko", "email": "dk@work.com", "msg": "I received the wrong shoe size. I ordered 42 but got 40."},
    {"name": "Linda Brown", "email": "linda.b@gmail.com", "msg": "My discount coupon code is not working."},
    {"name": "Alex Miller", "email": "alex@mail.com", "msg": "Where can I find the invoice for my latest purchase?"},
    {"name": "Kate White", "email": "kate.w@test.org", "msg": "I need to cancel my subscription immediately."},
    {"name": "Victor Vance", "email": "v.v@provider.net", "msg": "Are you open for delivery during the weekends?"},
    {"name": "Tom Wilson", "email": "tom.w@gmail.com", "msg": "My package was marked as delivered but I haven't received it."},
    {"name": "Svetlana Dev", "email": "sveta.dev@gmail.com", "msg": "I was charged twice for one order. Please refund the extra payment."},
    {"name": "Mark Spencer", "email": "mark.s@gmail.com", "msg": "The mobile app crashes whenever I try to add items to the cart."},
    {"name": "Julia Roberts", "email": "julia.p@fm.com", "msg": "How can I track my international shipment?"},
    {"name": "Robert Davis", "email": "rob.d@us.com", "msg": "Please change my account email to rob_new@us.com."},
    {"name": "Andrew Scott", "email": "andriy.v@mail.com", "msg": "The product does not match the photos on your website."},
    {"name": "Sarah Connor", "email": "sarah.m@gmail.com", "msg": "Do you offer any special discounts for students?"},
    {"name": "Paul Knight", "email": "pavel.k@corp.com", "msg": "The courier did not call me before arriving at my location."},
    {"name": "Emily Blunt", "email": "em.e@uk.com", "msg": "The tracking status is stuck on 'Processing' for a week."},
    {"name": "Nick Z", "email": "nick.z@gmail.com", "msg": "I forgot my password and cannot access my personal cabinet."},
    {"name": "Jessica Alba", "email": "jess@mail.com", "msg": "Can I return an item if it's been 15 days since purchase?"},
    {"name": "Artem Volkov", "email": "artem@net.com", "msg": "When will the X5 model be back in stock?"},
    {"name": "Sophia Loren", "email": "sophia.l@gmail.com", "msg": "I would like to apply for a job in your marketing team."},
    {"name": "Oksana Koval", "email": "ksana@mail.com", "msg": "There is a typo in my name on the delivery label, please fix it."}
]

file_path = 'data/sample_tickets.csv'

with open(file_path, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    # Required headers: 
    writer.writerow(['ticket_id', 'customer_name', 'email', 'message', 'created_at'])
    
    for i, t in enumerate(tickets, 1):
        # Generate random date within the last 5 days
        date = (datetime.now() - timedelta(days=random.randint(0, 5))).strftime('%Y-%m-%d %H:%M:%S')
        writer.writerow([f"{1000+i}", t['name'], t['email'], t['msg'], date])

print(f"Success! {file_path} created with 25 tickets.")