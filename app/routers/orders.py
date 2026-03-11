from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from datetime import datetime, timezone

from app.models.schemas import (
    Order, OrderCreate, OrderStatusUpdate,
    OrderStatus, OrderType, PaymentMethod,
)
from app.dependencies import (
    get_orders, save_orders, get_next_id,
    get_menus, get_customers, get_restaurants,
)

router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])

TAX_RATE = 0.08
DEFAULT_DELIVERY_FEE = 3.99


# ─────────────── GET /orders ───────────────

@router.get("/", response_model=list[Order])
def list_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[OrderStatus] = Query(None, description="Filter by order status"),
    order_type: Optional[OrderType] = Query(None, description="Filter by order type"),
    payment_method: Optional[PaymentMethod] = Query(None, description="Filter by payment method"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    min_total: Optional[float] = Query(None, ge=0, description="Minimum order total"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    restaurant_id: Optional[int] = Query(None, description="Filter by restaurant ID"),
    orders: list[dict] = Depends(get_orders),
):
    results = orders

    if status is not None:
        results = [o for o in results if o["status"] == status.value]
    if order_type is not None:
        results = [o for o in results if o["order_type"] == order_type.value]
    if payment_method is not None:
        results = [o for o in results if o["payment_method"] == payment_method.value]
    if date_from is not None:
        results = [o for o in results if o["ordered_at"] >= date_from]
    if date_to is not None:
        results = [o for o in results if o["ordered_at"] <= date_to]
    if min_total is not None:
        results = [o for o in results if o["total"] >= min_total]
    if customer_id is not None:
        results = [o for o in results if o["customer_id"] == customer_id]
    if restaurant_id is not None:
        results = [o for o in results if o["restaurant_id"] == restaurant_id]

    return results[skip : skip + limit]


# ─────────────── GET /orders/{id} ───────────────

@router.get("/{order_id}", response_model=Order)
def get_order(
    order_id: int,
    orders: list[dict] = Depends(get_orders),
):
    for o in orders:
        if o["id"] == order_id:
            return o
    raise HTTPException(status_code=404, detail=f"Order with id {order_id} not found")


# ─────────────── POST /orders ───────────────

@router.post("/", response_model=Order, status_code=201)
def create_order(
    order: OrderCreate,
    orders: list[dict] = Depends(get_orders),
    menus: list[dict] = Depends(get_menus),
    customers: list[dict] = Depends(get_customers),
    restaurants: list[dict] = Depends(get_restaurants),
):
    # Validate customer exists
    if not any(c["id"] == order.customer_id for c in customers):
        raise HTTPException(status_code=400, detail=f"Customer with id {order.customer_id} not found")

    # Validate restaurant exists
    if not any(r["id"] == order.restaurant_id for r in restaurants):
        raise HTTPException(status_code=400, detail=f"Restaurant with id {order.restaurant_id} not found")

    # Validate menu items exist and belong to the restaurant
    menu_lookup = {m["id"]: m for m in menus}
    for item in order.items:
        if item.menu_id not in menu_lookup:
            raise HTTPException(status_code=400, detail=f"Menu item with id {item.menu_id} not found")
        if menu_lookup[item.menu_id]["restaurant_id"] != order.restaurant_id:
            raise HTTPException(
                status_code=400,
                detail=f"Menu item {item.menu_id} does not belong to restaurant {order.restaurant_id}"
            )

    # Calculate totals
    subtotal = sum(item.unit_price * item.quantity for item in order.items)
    tax = round(subtotal * TAX_RATE, 2)
    delivery_fee = DEFAULT_DELIVERY_FEE if order.order_type == OrderType.delivery else 0.0
    total = round(subtotal + tax + delivery_fee + order.tip, 2)

    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    new_id = get_next_id(orders)
    new_order = {
        "id": new_id,
        "customer_id": order.customer_id,
        "restaurant_id": order.restaurant_id,
        "items": [item.model_dump() for item in order.items],
        "subtotal": round(subtotal, 2),
        "tax": tax,
        "delivery_fee": delivery_fee,
        "tip": order.tip,
        "total": total,
        "status": OrderStatus.pending.value,
        "payment_method": order.payment_method.value,
        "order_type": order.order_type.value,
        "ordered_at": now,
        "estimated_delivery": None,
        "delivered_at": None,
        "delivery_address": order.delivery_address.model_dump() if order.delivery_address else None,
    }

    orders.append(new_order)
    save_orders(orders)
    return new_order


# ─────────────── PATCH /orders/{id}/status ───────────────

@router.patch("/{order_id}/status", response_model=Order)
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    orders: list[dict] = Depends(get_orders),
):
    # Define valid status transitions
    valid_transitions = {
        "pending": ["preparing", "cancelled"],
        "preparing": ["in_transit", "cancelled"],
        "in_transit": ["delivered"],
        "delivered": ["completed"],
        "completed": [],
        "cancelled": [],
    }

    for i, o in enumerate(orders):
        if o["id"] == order_id:
            current_status = o["status"]
            new_status = status_update.status.value

            if new_status not in valid_transitions.get(current_status, []):
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot transition from '{current_status}' to '{new_status}'. "
                           f"Valid transitions: {valid_transitions.get(current_status, [])}"
                )

            o["status"] = new_status

            # Set delivered_at timestamp when delivered
            if new_status == "delivered":
                o["delivered_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

            orders[i] = o
            save_orders(orders)
            return o

    raise HTTPException(status_code=404, detail=f"Order with id {order_id} not found")


# ─────────────── DELETE /orders/{id} (cancel) ───────────────

@router.delete("/{order_id}", response_model=Order)
def cancel_order(
    order_id: int,
    orders: list[dict] = Depends(get_orders),
):
    for i, o in enumerate(orders):
        if o["id"] == order_id:
            if o["status"] in ("delivered", "completed", "cancelled"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot cancel order with status '{o['status']}'"
                )
            o["status"] = "cancelled"
            orders[i] = o
            save_orders(orders)
            return o
    raise HTTPException(status_code=404, detail=f"Order with id {order_id} not found")


# ─────────────── GET /orders/{id}/invoice ───────────────

@router.get("/{order_id}/invoice")
def get_order_invoice(
    order_id: int,
    orders: list[dict] = Depends(get_orders),
    menus: list[dict] = Depends(get_menus),
    customers: list[dict] = Depends(get_customers),
    restaurants: list[dict] = Depends(get_restaurants),
):
    order = None
    for o in orders:
        if o["id"] == order_id:
            order = o
            break
    if not order:
        raise HTTPException(status_code=404, detail=f"Order with id {order_id} not found")

    # Lookup restaurant and customer names
    menu_lookup = {m["id"]: m for m in menus}
    customer_name = "Unknown"
    for c in customers:
        if c["id"] == order["customer_id"]:
            customer_name = f"{c['first_name']} {c['last_name']}"
            break

    restaurant_name = "Unknown"
    for r in restaurants:
        if r["id"] == order["restaurant_id"]:
            restaurant_name = r["name"]
            break

    # Build line items
    line_items = []
    for item in order["items"]:
        menu_item = menu_lookup.get(item["menu_id"], {})
        line_items.append({
            "menu_item": menu_item.get("name", f"Item #{item['menu_id']}"),
            "quantity": item["quantity"],
            "unit_price": item["unit_price"],
            "line_total": round(item["unit_price"] * item["quantity"], 2),
            "special_instructions": item.get("special_instructions"),
        })

    return {
        "invoice_for_order": order_id,
        "restaurant": restaurant_name,
        "customer": customer_name,
        "order_type": order["order_type"],
        "ordered_at": order["ordered_at"],
        "status": order["status"],
        "line_items": line_items,
        "subtotal": order["subtotal"],
        "tax": order["tax"],
        "delivery_fee": order["delivery_fee"],
        "tip": order["tip"],
        "total": order["total"],
        "payment_method": order["payment_method"],
    }
