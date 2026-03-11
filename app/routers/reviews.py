from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from datetime import datetime, timezone

from app.models.schemas import Review, ReviewCreate, ReviewUpdate
from app.dependencies import (
    get_reviews, save_reviews, get_next_id,
    get_customers, get_restaurants, get_orders,
)

router = APIRouter(prefix="/api/v1/reviews", tags=["Reviews"])


# ─────────────── GET /reviews ───────────────

@router.get("/", response_model=list[Review])
def list_reviews(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    rating_min: Optional[int] = Query(None, ge=1, le=5, description="Minimum rating"),
    verified: Optional[bool] = Query(None, description="Filter verified purchases only"),
    restaurant_id: Optional[int] = Query(None, description="Filter by restaurant ID"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    reviews: list[dict] = Depends(get_reviews),
):
    results = reviews

    if rating_min is not None:
        results = [rv for rv in results if rv["rating"] >= rating_min]
    if verified is not None:
        results = [rv for rv in results if rv["is_verified_purchase"] == verified]
    if restaurant_id is not None:
        results = [rv for rv in results if rv["restaurant_id"] == restaurant_id]
    if customer_id is not None:
        results = [rv for rv in results if rv["customer_id"] == customer_id]

    return results[skip : skip + limit]


# ─────────────── GET /reviews/top ───────────────

@router.get("/top", response_model=list[Review])
def get_top_reviews(
    limit: int = Query(5, ge=1, le=50, description="Number of top reviews"),
    reviews: list[dict] = Depends(get_reviews),
):
    sorted_reviews = sorted(reviews, key=lambda rv: (-rv["rating"], -rv["helpful_count"]))
    return sorted_reviews[:limit]


# ─────────────── GET /reviews/{id} ───────────────

@router.get("/{review_id}", response_model=Review)
def get_review(
    review_id: int,
    reviews: list[dict] = Depends(get_reviews),
):
    for rv in reviews:
        if rv["id"] == review_id:
            return rv
    raise HTTPException(status_code=404, detail=f"Review with id {review_id} not found")


# ─────────────── POST /reviews ───────────────

@router.post("/", response_model=Review, status_code=201)
def create_review(
    review: ReviewCreate,
    reviews: list[dict] = Depends(get_reviews),
    customers: list[dict] = Depends(get_customers),
    restaurants: list[dict] = Depends(get_restaurants),
    orders: list[dict] = Depends(get_orders),
):
    # Validate customer exists
    if not any(c["id"] == review.customer_id for c in customers):
        raise HTTPException(status_code=400, detail=f"Customer with id {review.customer_id} not found")

    # Validate restaurant exists
    if not any(r["id"] == review.restaurant_id for r in restaurants):
        raise HTTPException(status_code=400, detail=f"Restaurant with id {review.restaurant_id} not found")

    # Check if order_id is valid and belongs to the customer/restaurant
    is_verified = False
    if review.order_id is not None:
        order = None
        for o in orders:
            if o["id"] == review.order_id:
                order = o
                break
        if not order:
            raise HTTPException(status_code=400, detail=f"Order with id {review.order_id} not found")
        if order["customer_id"] != review.customer_id:
            raise HTTPException(status_code=400, detail="Order does not belong to this customer")
        if order["restaurant_id"] != review.restaurant_id:
            raise HTTPException(status_code=400, detail="Order does not belong to this restaurant")
        is_verified = True

    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    new_id = get_next_id(reviews)
    new_review = {
        "id": new_id,
        "customer_id": review.customer_id,
        "restaurant_id": review.restaurant_id,
        "order_id": review.order_id,
        "rating": review.rating,
        "title": review.title,
        "comment": review.comment,
        "food_rating": review.food_rating,
        "service_rating": review.service_rating,
        "delivery_rating": review.delivery_rating,
        "created_at": now,
        "updated_at": None,
        "is_verified_purchase": is_verified,
        "helpful_count": 0,
        "images": review.images,
    }

    reviews.append(new_review)
    save_reviews(reviews)
    return new_review


# ─────────────── PUT /reviews/{id} ───────────────

@router.put("/{review_id}", response_model=Review)
def update_review(
    review_id: int,
    review: ReviewUpdate,
    reviews: list[dict] = Depends(get_reviews),
):
    for i, rv in enumerate(reviews):
        if rv["id"] == review_id:
            update_data = review.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                rv[key] = value
            rv["updated_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            reviews[i] = rv
            save_reviews(reviews)
            return rv
    raise HTTPException(status_code=404, detail=f"Review with id {review_id} not found")


# ─────────────── DELETE /reviews/{id} ───────────────

@router.delete("/{review_id}", status_code=204)
def delete_review(
    review_id: int,
    reviews: list[dict] = Depends(get_reviews),
):
    for i, rv in enumerate(reviews):
        if rv["id"] == review_id:
            reviews.pop(i)
            save_reviews(reviews)
            return
    raise HTTPException(status_code=404, detail=f"Review with id {review_id} not found")


# ─────────────── PATCH /reviews/{id}/helpful ───────────────

@router.patch("/{review_id}/helpful", response_model=Review)
def increment_helpful(
    review_id: int,
    reviews: list[dict] = Depends(get_reviews),
):
    for i, rv in enumerate(reviews):
        if rv["id"] == review_id:
            rv["helpful_count"] += 1
            reviews[i] = rv
            save_reviews(reviews)
            return rv
    raise HTTPException(status_code=404, detail=f"Review with id {review_id} not found")
