from fastapi import FastAPI, HTTPException
from database import get_connection
from schemas import ProductCreate, ProductUpdate, UserCreate, OrderCreate

app = FastAPI(title="5FTY3 E-Commerce API")


@app.get("/")
def root():
    return {
        "message": "Welcome to the 5FTY3 E-Commerce API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# GET all products
@app.get("/products")
def get_products():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, name, description, price, stock, image_url
        FROM products
        ORDER BY id
        """
    )

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "products": [
            {
                "id": product[0],
                "name": product[1],
                "description": product[2],
                "price": float(product[3]),
                "stock": product[4],
                "image_url": product[5]
            }
            for product in products
        ]
    }


# GET one product
@app.get("/products/{product_id}")
def get_product(product_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, name, description, price, stock, image_url
        FROM products
        WHERE id = %s
        """,
        (product_id,)
    )

    product = cursor.fetchone()

    cursor.close()
    connection.close()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {
        "id": product[0],
        "name": product[1],
        "description": product[2],
        "price": float(product[3]),
        "stock": product[4],
        "image_url": product[5]
    }


# CREATE a product
@app.post("/products", status_code=201)
def create_product(product: ProductCreate):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO products
        (name, description, price, stock, image_url)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id, name, description, price, stock, image_url
        """,
        (
            product.name,
            product.description,
            product.price,
            product.stock,
            product.image_url
        )
    )

    new_product = cursor.fetchone()

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "id": new_product[0],
        "name": new_product[1],
        "description": new_product[2],
        "price": float(new_product[3]),
        "stock": new_product[4],
        "image_url": new_product[5]
    }


# UPDATE a product
@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    product: ProductUpdate
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id
        FROM products
        WHERE id = %s
        """,
        (product_id,)
    )

    existing_product = cursor.fetchone()

    if existing_product is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    update_data = product.model_dump(
        exclude_unset=True
    )

    if not update_data:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    fields = []
    values = []

    for field, value in update_data.items():
        fields.append(f"{field} = %s")
        values.append(value)

    values.append(product_id)

    query = f"""
        UPDATE products
        SET {", ".join(fields)}
        WHERE id = %s
        RETURNING id, name, description, price, stock, image_url
    """

    cursor.execute(query, values)

    updated_product = cursor.fetchone()

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "id": updated_product[0],
        "name": updated_product[1],
        "description": updated_product[2],
        "price": float(updated_product[3]),
        "stock": updated_product[4],
        "image_url": updated_product[5]
    }


# DELETE a product
@app.delete("/products/{product_id}")
def delete_product(product_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM products
        WHERE id = %s
        RETURNING id
        """,
        (product_id,)
    )

    deleted_product = cursor.fetchone()

    if deleted_product is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Product deleted successfully",
        "product_id": deleted_product[0]
    }


    # CREATE a user
@app.post("/users", status_code=201)
def create_user(user: UserCreate):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id
        FROM users
        WHERE email = %s
        """,
        (user.email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists"
        )

    cursor.execute(
        """
        INSERT INTO users
        (name, email, password)
        VALUES (%s, %s, %s)
        RETURNING id, name, email, created_at
        """,
        (
            user.name,
            user.email,
            user.password
        )
    )

    new_user = cursor.fetchone()

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "id": new_user[0],
        "name": new_user[1],
        "email": new_user[2],
        "created_at": new_user[3]
    }


# GET all users
@app.get("/users")
def get_users():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, name, email, created_at
        FROM users
        ORDER BY id
        """
    )

    users = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "users": [
            {
                "id": user[0],
                "name": user[1],
                "email": user[2],
                "created_at": user[3]
            }
            for user in users
        ]
    }


# GET one user
@app.get("/users/{user_id}")
def get_user(user_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, name, email, created_at
        FROM users
        WHERE id = %s
        """,
        (user_id,)
    )

    user = cursor.fetchone()

    cursor.close()
    connection.close()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "id": user[0],
        "name": user[1],
        "email": user[2],
        "created_at": user[3]
    }

    # CREATE an order
@app.post("/orders", status_code=201)
def create_order(order: OrderCreate):

    connection = get_connection()
    cursor = connection.cursor()

    # Check if user exists
    cursor.execute(
        """
        SELECT id
        FROM users
        WHERE id = %s
        """,
        (order.user_id,)
    )

    user = cursor.fetchone()

    if user is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    total_amount = 0
    order_items = []

    # Check products and calculate total
    for item in order.items:

        cursor.execute(
            """
            SELECT id, name, price, stock
            FROM products
            WHERE id = %s
            """,
            (item.product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            cursor.close()
            connection.close()

            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        product_id = product[0]
        product_name = product[1]
        product_price = float(product[2])
        product_stock = product[3]

        if item.quantity <= 0:
            cursor.close()
            connection.close()

            raise HTTPException(
                status_code=400,
                detail="Quantity must be greater than zero"
            )

        if item.quantity > product_stock:
            cursor.close()
            connection.close()

            raise HTTPException(
                status_code=400,
                detail=f"Not enough stock for {product_name}"
            )

        item_total = product_price * item.quantity

        total_amount += item_total

        order_items.append(
            {
                "product_id": product_id,
                "quantity": item.quantity,
                "price": product_price
            }
        )

    # Create the order
    cursor.execute(
        """
        INSERT INTO orders
        (user_id, total_amount, status)
        VALUES (%s, %s, %s)
        RETURNING id, user_id, total_amount, status, created_at
        """,
        (
            order.user_id,
            total_amount,
            "pending"
        )
    )

    new_order = cursor.fetchone()

    order_id = new_order[0]

    # Create order items and update stock
    for item in order_items:

        cursor.execute(
            """
            INSERT INTO order_items
            (order_id, product_id, quantity, price)
            VALUES (%s, %s, %s, %s)
            """,
            (
                order_id,
                item["product_id"],
                item["quantity"],
                item["price"]
            )
        )

        cursor.execute(
            """
            UPDATE products
            SET stock = stock - %s
            WHERE id = %s
            """,
            (
                item["quantity"],
                item["product_id"]
            )
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "id": new_order[0],
        "user_id": new_order[1],
        "total_amount": float(new_order[2]),
        "status": new_order[3],
        "created_at": new_order[4],
        "items": order_items
    }
