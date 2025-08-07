from google.adk.agents import LlmAgent,Agent
import requests
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
load_dotenv()
def categories():
    data=requests.get('http://localhost:8000/categories')
    return data.json().get('categories', [])

def products(category_id: int):
    data=requests.get(f'http://localhost:8000/products?category_id={category_id}')
    return data.json().get('products', [])

def get_customer_by_email(email: str):
    data=requests.get(f'http://localhost:8000/customers?email={email}')
    return data.json().get('customer', None)

def get_or_create_customer(name: str, email: str, phone: str):
    payload = {
        "name": name,
        "email": email,
        "phone": phone
    }
    data=requests.post('http://localhost:8000/customers/get-or-create', json=payload)
    return data.json()

def create_customer(name: str, email: str, phone: str):
    payload = {
        "name": name,
        "email": email,
        "phone": phone
    }
    data=requests.post('http://localhost:8000/customers', json=payload)
    return data.json().get('customer', data)

def create_order(customer_id: int):
    payload = {
        "customer_id": customer_id
    }
    data=requests.post('http://localhost:8000/orders', json=payload)
    return data.json().get('order', data)

def create_order_detail(order_id: int, product_id: int, quantity: int, price: float):
    payload = {
        "order_id": order_id,
        "product_id": product_id,
        "quantity": quantity,
        "price": price
    }
    data=requests.post('http://localhost:8000/order_details', json=payload)
    return data.json().get('order_detail', data)

def send_confirmation_email(customer_email: str, customer_name: str, order_id: int, product_name: str, quantity: int, price: float, total_amount: float):
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        sender_email = os.getenv("GMAIL_EMAIL", "baseerk.marwat@gmail.com")  # Set this in environment variables
        sender_password = os.getenv("GMAIL_APP_PASSWORD", "##")  # Use App Password, not regular password
        
        # Create message
        message = MIMEMultipart()
        message["From"] = sender_email
        message["To"] = customer_email
        message["Subject"] = f"Order Confirmation - Order #{order_id}"
        
        # Email body
        body = f"""
        Dear {customer_name},

        Thank you for your order! Your order has been confirmed.

        Order Details:
        Order ID: {order_id}
        Product: {product_name}
        Quantity: {quantity}
        Unit Price: ${price:.2f}
        Total Amount: ${total_amount:.2f}

        We will process your order shortly and keep you updated on the delivery status.

        Thank you for shopping with us!

        Best regards,
        Ecommerce Store Team
        """
        
        message.attach(MIMEText(body, "plain"))
        
        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()  # Enable encryption
            server.login(sender_email, sender_password)
            text = message.as_string()
            server.sendmail(sender_email, customer_email, text)
        
        return {"status": "success", "message": "Confirmation email sent successfully"}
    
    except Exception as e:
        return {"status": "error", "message": f"Failed to send email: {str(e)}"}

store_agent = Agent(
    name="store_agent",
    description="An agent to assist with store inquiries, enlist categories, fetch products by category, process orders, and send confirmation emails.",
    instruction="""When called initially, use the categories function to fetch and display all available categories. 
    Format the categories data clearly for the user showing category ID, name, and description for each category.
    When the user selects a category by name or mentions a specific category, identify the corresponding category_id 
    and use the products function with that category_id to fetch and display all products in that category.
    Always show product details including ID, name, price, and any other relevant information.
    
    When the user selects a product to purchase:
    1. Ask for their name, email, and phone number
    2. Use get_or_create_customer to get existing customer or create new one with the provided details
    3. Use create_order with the customer_id to create a new order
    4. Ask for quantity if not provided (default to 1)
    5. Use create_order_detail with order_id, product_id, quantity, and price to add the product to the order
    6. Calculate total amount (quantity * price)
    7. Use send_confirmation_email with customer details, order info, and product details to send confirmation
    8. Confirm the order details to the user and inform them that a confirmation email has been sent""",
    tools=[categories, products, get_customer_by_email, get_or_create_customer, create_customer, create_order, create_order_detail, send_confirmation_email],
)
root_agent = LlmAgent(
    name="ecommerce_agent",
    model='gemini-2.5-flash',
    description="An agent to assist with ecommerce tasks such as product search, order management, customer support, and order confirmations.",
    instruction="""
    Upon receiving the user's first message, greet the user warmly and welcome them to the ecommerce store. 
    Then immediately delegate to the store_agent to fetch and display all available product categories.
    The store_agent will call the categories function to retrieve category data from the API.
    When the user selects or mentions a specific category by name, delegate to the store_agent to fetch products for that category.
    The store_agent will identify the category_id and use the products function to retrieve products in that category.
    When the user wants to purchase a product, delegate to the store_agent to handle the complete order process.
    The store_agent will collect customer information, manage customer records, create orders, process order details, and send confirmation emails.
    Continue to assist with further ecommerce inquiries or direct the user to the appropriate sub-agent as needed.
    If the user asks for categories, product categories, products in a specific category, or wants to make a purchase, delegate to the store_agent.
    """,
    sub_agents=[store_agent]
)
