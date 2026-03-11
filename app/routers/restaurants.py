from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from app.models.schemas import (
    Restaurant, RestaurantCreate, RestaurantUpdate,
)
from app.dependencies import (
    get_restaurants, save_restaurants, get_next_id,
    get_menus, get_orders, get_reviews,
)

router = APIRouter(prefix="/api/v1/restaurants", tags=["Restaurants"])


# ─────────────── GET /restaurants ───────────────

@router.get("/", response_model=list[Restaurant])
def list_restaurants(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max records to return"),
    cuisine: Optional[str] = Query(None, description="Filter by cuisine type"),
    rating_min: Optional[float] = Query(None, ge=0, le=5, description="Minimum rating"),
    is_active: Optional[bool] = Query(None, description="Filter active/inactive"),
    delivery: Optional[bool] = Query(None, description="Filter by delivery availability"),
    city: Optional[str] = Query(None, description="Filter by city"),
    restaurants: list[dict] = Depends(get_restaurants),
):
    results = restaurants

    if cuisine is not None:
        results = [r for r in results if r["cuisine"].lower() == cuisine.lower()]
    if rating_min is not None:
        results = [r for r in results if r["rating"] >= rating_min]
    if is_active is not None:
        results = [r for r in results if r["is_active"] == is_active]
    if delivery is not None:
        results = [r for r in results if r["delivery_available"] == delivery]
    if city is not None:
        results = [r for r in results if r["address"]["city"].lower() == city.lower()]

    return results[skip : skip + limit]


# ─────────────── GET /restaurants/search ───────────────

@router.get("/search", response_model=list[Restaurant])
def search_restaurants(
    q: str = Query(..., min_length=1, description="Search query for name or cuisine"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    restaurants: list[dict] = Depends(get_restaurants),
):
    query = q.lower()
    results = [
        r for r in restaurants
        if query in r["name"].lower() or query in r["cuisine"].lower()
    ]
    return results[skip : skip + limit]


# ─────────────── GET /restaurants/cuisine/{cuisine} ───────────────

@router.get("/cuisine/{cuisine}", response_model=list[Restaurant])
def get_restaurants_by_cuisine(
    cuisine: str,
    restaurants: list[dict] = Depends(get_restaurants),
):
    results = [r for r in restaurants if r["cuisine"].lower() == cuisine.lower()]
    if not results:
        raise HTTPException(status_code=404, detail=f"No restaurants found for cuisine: {cuisine}")
    return results


# ─────────────── GET /restaurants/{id} ───────────────

@router.get("/{restaurant_id}", response_model=Restaurant)
def get_restaurant(
    restaurant_id: int,
    restaurants: list[dict] = Depends(get_restaurants),
):
    for r in restaurants:
        if r["id"] == restaurant_id:
            return r
    raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")


# ─────────────── POST /restaurants ───────────────

@router.post("/", response_model=Restaurant, status_code=201)
def create_restaurant(
    restaurant: RestaurantCreate,
    restaurants: list[dict] = Depends(get_restaurants),
):
    new_id = get_next_id(restaurants)
    new_restaurant = {"id": new_id, **restaurant.model_dump()}
    restaurants.append(new_restaurant)
    save_restaurants(restaurants)
    return new_restaurant


# ─────────────── PUT /restaurants/{id} ───────────────

@router.put("/{restaurant_id}", response_model=Restaurant)
def update_restaurant(
    restaurant_id: int,
    restaurant: RestaurantCreate,
    restaurants: list[dict] = Depends(get_restaurants),
):
    for i, r in enumerate(restaurants):
        if r["id"] == restaurant_id:
            updated = {"id": restaurant_id, **restaurant.model_dump()}
            restaurants[i] = updated
            save_restaurants(restaurants)
            return updated
    raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")


# ─────────────── PATCH /restaurants/{id} ───────────────

@router.patch("/{restaurant_id}", response_model=Restaurant)
def partial_update_restaurant(
    restaurant_id: int,
    restaurant: RestaurantUpdate,
    restaurants: list[dict] = Depends(get_restaurants),
):
    for i, r in enumerate(restaurants):
        if r["id"] == restaurant_id:
            update_data = restaurant.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                if isinstance(value, dict) and isinstance(r.get(key), dict):
                    r[key].update(value)
                else:
                    r[key] = value
            restaurants[i] = r
            save_restaurants(restaurants)
            return r
    raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")


# ─────────────── DELETE /restaurants/{id} ───────────────

@router.delete("/{restaurant_id}", status_code=204)
def delete_restaurant(
    restaurant_id: int,
    restaurants: list[dict] = Depends(get_restaurants),
):
    for i, r in enumerate(restaurants):
        if r["id"] == restaurant_id:
            restaurants.pop(i)
            save_restaurants(restaurants)
            return
    raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")


# ─────────────── GET /restaurants/{id}/menus ───────────────

@router.get("/{restaurant_id}/menus")
def get_restaurant_menus(
    restaurant_id: int,
    restaurants: list[dict] = Depends(get_restaurants),
    menus: list[dict] = Depends(get_menus),
):
    if not any(r["id"] == restaurant_id for r in restaurants):
        raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")
    return [m for m in menus if m["restaurant_id"] == restaurant_id]


# ─────────────── GET /restaurants/{id}/orders ───────────────

@router.get("/{restaurant_id}/orders")
def get_restaurant_orders(
    restaurant_id: int,
    restaurants: list[dict] = Depends(get_restaurants),
    orders: list[dict] = Depends(get_orders),
):
    if not any(r["id"] == restaurant_id for r in restaurants):
        raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")
    return [o for o in orders if o["restaurant_id"] == restaurant_id]


# ─────────────── GET /restaurants/{id}/reviews ───────────────

@router.get("/{restaurant_id}/reviews")
def get_restaurant_reviews(
    restaurant_id: int,
    restaurants: list[dict] = Depends(get_restaurants),
    reviews: list[dict] = Depends(get_reviews),
):
    if not any(r["id"] == restaurant_id for r in restaurants):
        raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")
    return [rv for rv in reviews if rv["restaurant_id"] == restaurant_id]


# ─────────────── GET /restaurants/{id}/stats ───────────────

@router.get("/{restaurant_id}/stats")
def get_restaurant_stats(
    restaurant_id: int,
    restaurants: list[dict] = Depends(get_restaurants),
    orders: list[dict] = Depends(get_orders),
    reviews: list[dict] = Depends(get_reviews),
    menus: list[dict] = Depends(get_menus),
):
    restaurant = None
    for r in restaurants:
        if r["id"] == restaurant_id:
            restaurant = r
            break
    if not restaurant:
        raise HTTPException(status_code=404, detail=f"Restaurant with id {restaurant_id} not found")

    rest_orders = [o for o in orders if o["restaurant_id"] == restaurant_id]
    rest_reviews = [rv for rv in reviews if rv["restaurant_id"] == restaurant_id]
    rest_menus = [m for m in menus if m["restaurant_id"] == restaurant_id]

    total_revenue = sum(o["total"] for o in rest_orders if o["status"] not in ("cancelled",))
    avg_rating = (
        sum(rv["rating"] for rv in rest_reviews) / len(rest_reviews)
        if rest_reviews else 0
    )

    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant["name"],
        "total_menu_items": len(rest_menus),
        "total_orders": len(rest_orders),
        "completed_orders": len([o for o in rest_orders if o["status"] in ("delivered", "completed")]),
        "cancelled_orders": len([o for o in rest_orders if o["status"] == "cancelled"]),
        "total_revenue": round(total_revenue, 2),
        "total_reviews": len(rest_reviews),
        "average_rating": round(avg_rating, 2),
    }
