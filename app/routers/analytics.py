from fastapi import APIRouter, Depends, Query
from typing import Optional
from collections import Counter

from app.dependencies import (
    get_restaurants, get_menus, get_orders,
    get_customers, get_reviews,
)

router = APIRouter(prefix="/api/v1/analytics", tags=["Analytics"])


# ─────────────── GET /analytics/dashboard ───────────────

@router.get("/dashboard")
def get_dashboard(
    restaurants: list[dict] = Depends(get_restaurants),
    menus: list[dict] = Depends(get_menus),
    orders: list[dict] = Depends(get_orders),
    customers: list[dict] = Depends(get_customers),
    reviews: list[dict] = Depends(get_reviews),
):
    active_orders = [o for o in orders if o["status"] not in ("cancelled",)]
    total_revenue = sum(o["total"] for o in active_orders)

    return {
        "total_restaurants": len(restaurants),
        "active_restaurants": len([r for r in restaurants if r["is_active"]]),
        "total_menu_items": len(menus),
        "available_menu_items": len([m for m in menus if m["is_available"]]),
        "total_customers": len(customers),
        "premium_customers": len([c for c in customers if c["is_premium"]]),
        "total_orders": len(orders),
        "total_revenue": round(total_revenue, 2),
        "total_reviews": len(reviews),
        "average_review_rating": round(
            sum(rv["rating"] for rv in reviews) / len(reviews), 2
        ) if reviews else 0,
    }


# ─────────────── GET /analytics/popular-items ───────────────

@router.get("/popular-items")
def get_popular_items(
    limit: int = Query(5, ge=1, le=50),
    orders: list[dict] = Depends(get_orders),
    menus: list[dict] = Depends(get_menus),
):
    # Count how many times each menu item was ordered (by total quantity)
    item_counts: Counter = Counter()
    for order in orders:
        if order["status"] == "cancelled":
            continue
        for item in order["items"]:
            item_counts[item["menu_id"]] += item["quantity"]

    menu_lookup = {m["id"]: m for m in menus}
    popular = []
    for menu_id, count in item_counts.most_common(limit):
        menu_item = menu_lookup.get(menu_id, {})
        popular.append({
            "menu_id": menu_id,
            "name": menu_item.get("name", f"Item #{menu_id}"),
            "restaurant_id": menu_item.get("restaurant_id"),
            "price": menu_item.get("price"),
            "times_ordered": count,
        })

    return popular


# ─────────────── GET /analytics/top-restaurants ───────────────

@router.get("/top-restaurants")
def get_top_restaurants(
    limit: int = Query(5, ge=1, le=50),
    restaurants: list[dict] = Depends(get_restaurants),
    reviews: list[dict] = Depends(get_reviews),
):
    # Calculate average rating per restaurant from reviews
    ratings: dict[int, list[int]] = {}
    for rv in reviews:
        rid = rv["restaurant_id"]
        if rid not in ratings:
            ratings[rid] = []
        ratings[rid].append(rv["rating"])

    results = []
    for r in restaurants:
        rid = r["id"]
        review_ratings = ratings.get(rid, [])
        avg_review_rating = (
            round(sum(review_ratings) / len(review_ratings), 2)
            if review_ratings else r["rating"]
        )
        results.append({
            "restaurant_id": rid,
            "name": r["name"],
            "cuisine": r["cuisine"],
            "listed_rating": r["rating"],
            "average_review_rating": avg_review_rating,
            "total_reviews": len(review_ratings),
        })

    results.sort(key=lambda x: (-x["average_review_rating"], -x["total_reviews"]))
    return results[:limit]


# ─────────────── GET /analytics/revenue ───────────────

@router.get("/revenue")
def get_revenue(
    period: Optional[str] = Query("daily", description="Group by: daily, monthly, or total"),
    orders: list[dict] = Depends(get_orders),
):
    active_orders = [o for o in orders if o["status"] not in ("cancelled",)]

    if period == "total":
        return {
            "period": "total",
            "total_revenue": round(sum(o["total"] for o in active_orders), 2),
            "total_orders": len(active_orders),
            "average_order_value": round(
                sum(o["total"] for o in active_orders) / len(active_orders), 2
            ) if active_orders else 0,
        }

    # Group by period
    revenue_map: dict[str, dict] = {}
    for o in active_orders:
        date_str = o["ordered_at"][:10]  # YYYY-MM-DD
        key = date_str if period == "daily" else date_str[:7]  # YYYY-MM for monthly

        if key not in revenue_map:
            revenue_map[key] = {"revenue": 0.0, "order_count": 0}
        revenue_map[key]["revenue"] += o["total"]
        revenue_map[key]["order_count"] += 1

    breakdown = [
        {
            "period": key,
            "revenue": round(data["revenue"], 2),
            "order_count": data["order_count"],
        }
        for key, data in sorted(revenue_map.items())
    ]

    return {
        "group_by": period,
        "breakdown": breakdown,
        "total_revenue": round(sum(o["total"] for o in active_orders), 2),
    }


# ─────────────── GET /analytics/orders/status-summary ───────────────

@router.get("/orders/status-summary")
def get_order_status_summary(
    orders: list[dict] = Depends(get_orders),
):
    status_counts: Counter = Counter()
    for o in orders:
        status_counts[o["status"]] += 1

    return {
        "total_orders": len(orders),
        "by_status": dict(status_counts),
    }


# ─────────────── GET /analytics/customers/top-spenders ───────────────

@router.get("/customers/top-spenders")
def get_top_spenders(
    limit: int = Query(5, ge=1, le=50),
    customers: list[dict] = Depends(get_customers),
    orders: list[dict] = Depends(get_orders),
):
    # Calculate total spend per customer (excluding cancelled orders)
    spend_map: dict[int, float] = {}
    order_count_map: dict[int, int] = {}
    for o in orders:
        if o["status"] == "cancelled":
            continue
        cid = o["customer_id"]
        spend_map[cid] = spend_map.get(cid, 0) + o["total"]
        order_count_map[cid] = order_count_map.get(cid, 0) + 1

    customer_lookup = {c["id"]: c for c in customers}
    results = []
    for cid, total_spent in spend_map.items():
        customer = customer_lookup.get(cid, {})
        results.append({
            "customer_id": cid,
            "name": f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip(),
            "is_premium": customer.get("is_premium", False),
            "total_spent": round(total_spent, 2),
            "total_orders": order_count_map.get(cid, 0),
            "loyalty_points": customer.get("loyalty_points", 0),
        })

    results.sort(key=lambda x: -x["total_spent"])
    return results[:limit]
