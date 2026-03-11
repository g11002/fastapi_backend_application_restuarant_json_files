from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from app.models.schemas import Menu, MenuCreate, MenuUpdate, SpiceLevel
from app.dependencies import get_menus, save_menus, get_next_id

router = APIRouter(prefix="/api/v1/menus", tags=["Menus"])


# ─────────────── GET /menus ───────────────

@router.get("/", response_model=list[Menu])
def list_menus(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    vegetarian: Optional[bool] = Query(None, description="Filter vegetarian items"),
    vegan: Optional[bool] = Query(None, description="Filter vegan items"),
    gluten_free: Optional[bool] = Query(None, description="Filter gluten-free items"),
    spice_level: Optional[SpiceLevel] = Query(None, description="Filter by spice level"),
    category: Optional[str] = Query(None, description="Filter by menu category (e.g. Dessert)"),
    price_min: Optional[float] = Query(None, ge=0, description="Minimum price"),
    price_max: Optional[float] = Query(None, ge=0, description="Maximum price"),
    max_calories: Optional[int] = Query(None, ge=0, description="Maximum calories"),
    allergen_free: Optional[str] = Query(None, description="Exclude items with this allergen"),
    restaurant_id: Optional[int] = Query(None, description="Filter by restaurant ID"),
    menus: list[dict] = Depends(get_menus),
):
    results = menus

    if vegetarian is not None:
        results = [m for m in results if m["is_vegetarian"] == vegetarian]
    if vegan is not None:
        results = [m for m in results if m["is_vegan"] == vegan]
    if gluten_free is not None:
        results = [m for m in results if m["is_gluten_free"] == gluten_free]
    if spice_level is not None:
        results = [m for m in results if m["spice_level"] == spice_level.value]
    if category is not None:
        results = [m for m in results if m["category"].lower() == category.lower()]
    if price_min is not None:
        results = [m for m in results if m["price"] >= price_min]
    if price_max is not None:
        results = [m for m in results if m["price"] <= price_max]
    if max_calories is not None:
        results = [m for m in results if m["calories"] <= max_calories]
    if allergen_free is not None:
        allergen = allergen_free.lower()
        results = [m for m in results if allergen not in [a.lower() for a in m["allergens"]]]
    if restaurant_id is not None:
        results = [m for m in results if m["restaurant_id"] == restaurant_id]

    return results[skip : skip + limit]


# ─────────────── GET /menus/search ───────────────

@router.get("/search", response_model=list[Menu])
def search_menus(
    q: str = Query(..., min_length=1, description="Search by name or ingredient"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    menus: list[dict] = Depends(get_menus),
):
    query = q.lower()
    results = [
        m for m in menus
        if query in m["name"].lower()
        or query in m["description"].lower()
        or any(query in ing.lower() for ing in m["ingredients"])
    ]
    return results[skip : skip + limit]


# ─────────────── GET /menus/{id} ───────────────

@router.get("/{menu_id}", response_model=Menu)
def get_menu(
    menu_id: int,
    menus: list[dict] = Depends(get_menus),
):
    for m in menus:
        if m["id"] == menu_id:
            return m
    raise HTTPException(status_code=404, detail=f"Menu item with id {menu_id} not found")


# ─────────────── POST /menus ───────────────

@router.post("/", response_model=Menu, status_code=201)
def create_menu(
    menu: MenuCreate,
    menus: list[dict] = Depends(get_menus),
):
    new_id = get_next_id(menus)
    new_menu = {"id": new_id, **menu.model_dump()}
    menus.append(new_menu)
    save_menus(menus)
    return new_menu


# ─────────────── PUT /menus/{id} ───────────────

@router.put("/{menu_id}", response_model=Menu)
def update_menu(
    menu_id: int,
    menu: MenuCreate,
    menus: list[dict] = Depends(get_menus),
):
    for i, m in enumerate(menus):
        if m["id"] == menu_id:
            updated = {"id": menu_id, **menu.model_dump()}
            menus[i] = updated
            save_menus(menus)
            return updated
    raise HTTPException(status_code=404, detail=f"Menu item with id {menu_id} not found")


# ─────────────── PATCH /menus/{id}/availability ───────────────

@router.patch("/{menu_id}/availability", response_model=Menu)
def toggle_menu_availability(
    menu_id: int,
    menus: list[dict] = Depends(get_menus),
):
    for i, m in enumerate(menus):
        if m["id"] == menu_id:
            m["is_available"] = not m["is_available"]
            menus[i] = m
            save_menus(menus)
            return m
    raise HTTPException(status_code=404, detail=f"Menu item with id {menu_id} not found")


# ─────────────── DELETE /menus/{id} ───────────────

@router.delete("/{menu_id}", status_code=204)
def delete_menu(
    menu_id: int,
    menus: list[dict] = Depends(get_menus),
):
    for i, m in enumerate(menus):
        if m["id"] == menu_id:
            menus.pop(i)
            save_menus(menus)
            return
    raise HTTPException(status_code=404, detail=f"Menu item with id {menu_id} not found")
