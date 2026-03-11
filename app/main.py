from fastapi import FastAPI

from app.routers import restaurants, categories, menus, customers, orders, reviews, analytics

app = FastAPI(
    title="Restaurant Food API",
    description="A comprehensive REST API for managing restaurants, menus, customers, orders, and reviews.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Register routers
app.include_router(restaurants.router)
app.include_router(categories.router)
app.include_router(menus.router)
app.include_router(customers.router)
app.include_router(orders.router)
app.include_router(reviews.router)
app.include_router(analytics.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Restaurant Food API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "restaurants": "/api/v1/restaurants",
            "categories": "/api/v1/categories",
            "menus": "/api/v1/menus",
            "customers": "/api/v1/customers",
            "orders": "/api/v1/orders",
            "reviews": "/api/v1/reviews",
            "analytics": "/api/v1/analytics",
        },
    }


@app.get("/health", tags=["Root"])
def health_check():
    return {"status": "healthy"}
