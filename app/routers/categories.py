from fastapi import APIRouter, Depends, HTTPException
from typing import Optional

from app.models.schemas import Category, CategoryCreate, CategoryUpdate
from app.dependencies import (
    get_categories, save_categories, get_next_id,
    get_restaurants,
)

router = APIRouter(prefix="/api/v1/categories", tags=["Categories"])


# ─────────────── GET /categories ───────────────

@router.get("/", response_model=list[Category])
def list_categories(
    categories: list[dict] = Depends(get_categories),
):
    return categories


# ─────────────── GET /categories/{id} ───────────────

@router.get("/{category_id}", response_model=Category)
def get_category(
    category_id: int,
    categories: list[dict] = Depends(get_categories),
):
    for c in categories:
        if c["id"] == category_id:
            return c
    raise HTTPException(status_code=404, detail=f"Category with id {category_id} not found")


# ─────────────── POST /categories ───────────────

@router.post("/", response_model=Category, status_code=201)
def create_category(
    category: CategoryCreate,
    categories: list[dict] = Depends(get_categories),
):
    new_id = get_next_id(categories)
    new_category = {"id": new_id, **category.model_dump()}
    categories.append(new_category)
    save_categories(categories)
    return new_category


# ─────────────── PUT /categories/{id} ───────────────

@router.put("/{category_id}", response_model=Category)
def update_category(
    category_id: int,
    category: CategoryCreate,
    categories: list[dict] = Depends(get_categories),
):
    for i, c in enumerate(categories):
        if c["id"] == category_id:
            updated = {"id": category_id, **category.model_dump()}
            categories[i] = updated
            save_categories(categories)
            return updated
    raise HTTPException(status_code=404, detail=f"Category with id {category_id} not found")


# ─────────────── DELETE /categories/{id} ───────────────

@router.delete("/{category_id}", status_code=204)
def delete_category(
    category_id: int,
    categories: list[dict] = Depends(get_categories),
):
    for i, c in enumerate(categories):
        if c["id"] == category_id:
            categories.pop(i)
            save_categories(categories)
            return
    raise HTTPException(status_code=404, detail=f"Category with id {category_id} not found")


# ─────────────── GET /categories/{id}/restaurants ───────────────

@router.get("/{category_id}/restaurants")
def get_restaurants_by_category(
    category_id: int,
    categories: list[dict] = Depends(get_categories),
    restaurants: list[dict] = Depends(get_restaurants),
):
    if not any(c["id"] == category_id for c in categories):
        raise HTTPException(status_code=404, detail=f"Category with id {category_id} not found")
    return [r for r in restaurants if category_id in r.get("category_ids", [])]
