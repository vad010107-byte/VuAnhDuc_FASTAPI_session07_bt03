from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

# Khởi tạo ứng dụng FastAPI
app = FastAPI()

# =========================
# Database giả lập
# =========================

products_db = [
    {
        "id": 101,
        "name": "Bàn phím cơ",
        "stock": 5,
        "price": 1200000.0
    },
    {
        "id": 102,
        "name": "Chuột Gaming",
        "stock": 2,
        "price": 600000.0
    }
]

orders_db = []

# =========================
# Model nhận dữ liệu
# =========================

class OrderCreate(BaseModel):
    product_id: int
    quantity: int

# =========================
# API xem sản phẩm
# =========================

@app.get("/products")
def get_products():
    return products_db

# =========================
# API xem đơn hàng
# =========================

@app.get("/orders")
def get_orders():
    return orders_db

# =========================
# API tạo đơn hàng
# =========================

@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(data: OrderCreate):

    # ---------------------------------
    # Bước 1: Tìm sản phẩm
    # ---------------------------------
    product = next(
        (p for p in products_db if p["id"] == data.product_id),
        None
    )

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sản phẩm không tồn tại"
        )

    # ---------------------------------
    # Bước 2: Kiểm tra số lượng
    # ---------------------------------
    if data.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0"
        )

    # ---------------------------------
    # Bước 3: Kiểm tra tồn kho
    # ---------------------------------
    if data.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho"
        )

    # ---------------------------------
    # Bước 4: Trừ kho
    # ---------------------------------
    product["stock"] -= data.quantity

    # ---------------------------------
    # Bước 5: Tạo đơn hàng
    # ---------------------------------
    order = {
        "order_id": len(orders_db) + 1,
        "product_id": data.product_id,
        "product_name": product["name"],
        "quantity": data.quantity,
        "unit_price": product["price"],
        "total_price": data.quantity * product["price"]
    }

    # ---------------------------------
    # Bước 6: Lưu đơn hàng
    # ---------------------------------
    orders_db.append(order)

    # ---------------------------------
    # Bước 7: Trả kết quả
    # ---------------------------------
    return {
        "message": "Tạo đơn hàng thành công",
        "order": order
    }