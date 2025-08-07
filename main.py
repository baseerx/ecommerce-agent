from fastapi import FastAPI
from pydantic import BaseModel
from database import get_connection

app = FastAPI()

class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: str

class OrderCreate(BaseModel):
    customer_id: int

class OrderDetailCreate(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    price: float

@app.get("/categories")
def read_categories():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"categories": categories}

@app.get("/products")
def read_products(category_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products where category_id = %s", (category_id,))
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"products": products}


@app.get("/customers")
def get_customer_by_email(email: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers WHERE email = %s", (email,))
    customer = cursor.fetchone()
    cursor.close()
    conn.close()
    return {"customer": customer}


@app.post("/customers/get-or-create")
def get_or_create_customer(customer: CustomerCreate):
    conn = get_connection()
    cursor = conn.cursor()
    
    # First, try to get existing customer
    cursor.execute("SELECT * FROM customers WHERE email = %s", (customer.email,))
    existing_customer = cursor.fetchone()
    
    if existing_customer:
        cursor.close()
        conn.close()
        return {"customer": existing_customer, "created": False}
    
    # If customer doesn't exist, create new one
    cursor.execute(
        "INSERT INTO customers (name, email, phone) VALUES (%s, %s, %s) RETURNING *",
        (customer.name, customer.email, customer.phone)
    )
    new_customer = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return {"customer": new_customer, "created": True}


@app.post("/customers")
def create_customer(customer: CustomerCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customers (name, email, phone) VALUES (%s, %s, %s) RETURNING *",
        (customer.name, customer.email, customer.phone)
    )
    customer_record = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return {"customer": customer_record}


@app.post("/orders")
def create_order(order: OrderCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO orders (customer_id) VALUES (%s) RETURNING *",
        (order.customer_id,)
    )
    order_record = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return {"order": order_record}


@app.post("/order_details")
def create_order_detail(order_detail: OrderDetailCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO order_details (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s) RETURNING *",
        (order_detail.order_id, order_detail.product_id, order_detail.quantity, order_detail.price)
    )
    order_detail_record = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return {"order_detail": order_detail_record}
