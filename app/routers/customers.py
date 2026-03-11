from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from app.models.schemas import (
    Customer, CustomerCreate, CustomerUpdate,
    CustomerPreferencesUpdate, LoyaltyPointsUpdate,
)
from app.dependencies import (
    get_customers, save_customers, get_next_id,
    get_orders, get_reviews,
)

router = APIRouter(prefix="/api/v1/customers", tags=["Customers"])


# ─────────────── GET /customers ───────────────

@router.get("/", response_model=list[Customer])
def list_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    is_premium: Optional[bool] = Query(None, description="Filter premium customers"),
    city: Optional[str] = Query(None, description="Filter by city"),
    customers: list[dict] = Depends(get_customers),
):
    results = customers

    if is_premium is not None:
        results = [c for c in results if c["is_premium"] == is_premium]
    if city is not None:
        results = [c for c in results if c["address"]["city"].lower() == city.lower()]

    return results[skip : skip + limit]


# ─────────────── GET /customers/{id} ───────────────

@router.get("/{customer_id}", response_model=Customer)
def get_customer(
    customer_id: int,
    customers: list[dict] = Depends(get_customers),
):
    for c in customers:
        if c["id"] == customer_id:
            return c
    raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")


# ─────────────── POST /customers ───────────────

@router.post("/", response_model=Customer, status_code=201)
def create_customer(
    customer: CustomerCreate,
    customers: list[dict] = Depends(get_customers),
):
    # Check for duplicate email
    if any(c["email"] == customer.email for c in customers):
        raise HTTPException(status_code=400, detail="A customer with this email already exists")

    new_id = get_next_id(customers)
    new_customer = {"id": new_id, **customer.model_dump()}
    customers.append(new_customer)
    save_customers(customers)
    return new_customer


# ─────────────── PUT /customers/{id} ───────────────

@router.put("/{customer_id}", response_model=Customer)
def update_customer(
    customer_id: int,
    customer: CustomerCreate,
    customers: list[dict] = Depends(get_customers),
):
    for i, c in enumerate(customers):
        if c["id"] == customer_id:
            updated = {"id": customer_id, **customer.model_dump()}
            customers[i] = updated
            save_customers(customers)
            return updated
    raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")


# ─────────────── PATCH /customers/{id}/preferences ───────────────

@router.patch("/{customer_id}/preferences", response_model=Customer)
def update_customer_preferences(
    customer_id: int,
    prefs: CustomerPreferencesUpdate,
    customers: list[dict] = Depends(get_customers),
):
    for i, c in enumerate(customers):
        if c["id"] == customer_id:
            current_prefs = c.get("preferences", {})
            update_data = prefs.model_dump(exclude_unset=True)
            current_prefs.update(update_data)
            c["preferences"] = current_prefs
            customers[i] = c
            save_customers(customers)
            return c
    raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")


# ─────────────── DELETE /customers/{id} ───────────────

@router.delete("/{customer_id}", status_code=204)
def delete_customer(
    customer_id: int,
    customers: list[dict] = Depends(get_customers),
):
    for i, c in enumerate(customers):
        if c["id"] == customer_id:
            customers.pop(i)
            save_customers(customers)
            return
    raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")


# ─────────────── GET /customers/{id}/orders ───────────────

@router.get("/{customer_id}/orders")
def get_customer_orders(
    customer_id: int,
    customers: list[dict] = Depends(get_customers),
    orders: list[dict] = Depends(get_orders),
):
    if not any(c["id"] == customer_id for c in customers):
        raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")
    return [o for o in orders if o["customer_id"] == customer_id]


# ─────────────── GET /customers/{id}/reviews ───────────────

@router.get("/{customer_id}/reviews")
def get_customer_reviews(
    customer_id: int,
    customers: list[dict] = Depends(get_customers),
    reviews: list[dict] = Depends(get_reviews),
):
    if not any(c["id"] == customer_id for c in customers):
        raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")
    return [rv for rv in reviews if rv["customer_id"] == customer_id]


# ─────────────── GET /customers/{id}/loyalty ───────────────

@router.get("/{customer_id}/loyalty")
def get_customer_loyalty(
    customer_id: int,
    customers: list[dict] = Depends(get_customers),
    orders: list[dict] = Depends(get_orders),
):
    customer = None
    for c in customers:
        if c["id"] == customer_id:
            customer = c
            break
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")

    cust_orders = [o for o in orders if o["customer_id"] == customer_id and o["status"] != "cancelled"]
    total_spent = sum(o["total"] for o in cust_orders)

    return {
        "customer_id": customer_id,
        "name": f"{customer['first_name']} {customer['last_name']}",
        "is_premium": customer["is_premium"],
        "loyalty_points": customer["loyalty_points"],
        "total_orders": len(cust_orders),
        "total_spent": round(total_spent, 2),
    }


# ─────────────── PATCH /customers/{id}/loyalty ───────────────

@router.patch("/{customer_id}/loyalty", response_model=Customer)
def update_loyalty_points(
    customer_id: int,
    update: LoyaltyPointsUpdate,
    customers: list[dict] = Depends(get_customers),
):
    for i, c in enumerate(customers):
        if c["id"] == customer_id:
            new_points = c["loyalty_points"] + update.points
            if new_points < 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient loyalty points. Current: {c['loyalty_points']}, requested: {update.points}"
                )
            c["loyalty_points"] = new_points
            customers[i] = c
            save_customers(customers)
            return c
    raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")
