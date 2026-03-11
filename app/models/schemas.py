from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from enum import Enum


# ──────────────────────────── Enums ────────────────────────────

class SpiceLevel(str, Enum):
    none = "none"
    mild = "mild"
    medium = "medium"
    hot = "hot"


class OrderStatus(str, Enum):
    pending = "pending"
    preparing = "preparing"
    in_transit = "in_transit"
    delivered = "delivered"
    completed = "completed"
    cancelled = "cancelled"


class OrderType(str, Enum):
    dine_in = "dine_in"
    delivery = "delivery"
    pickup = "pickup"


class PaymentMethod(str, Enum):
    credit_card = "credit_card"
    debit_card = "debit_card"
    cash = "cash"
    digital_wallet = "digital_wallet"


# ──────────────────────────── Shared ────────────────────────────

class Address(BaseModel):
    street: str
    city: str
    state: str
    zip: str
    country: Optional[str] = None


class OpeningHourSlot(BaseModel):
    open: str
    close: str


class OpeningHours(BaseModel):
    monday: Optional[OpeningHourSlot] = None
    tuesday: Optional[OpeningHourSlot] = None
    wednesday: Optional[OpeningHourSlot] = None
    thursday: Optional[OpeningHourSlot] = None
    friday: Optional[OpeningHourSlot] = None
    saturday: Optional[OpeningHourSlot] = None
    sunday: Optional[OpeningHourSlot] = None


# ──────────────────────────── Restaurant ────────────────────────

class RestaurantBase(BaseModel):
    name: str
    cuisine: str
    address: Address
    phone: str
    email: str
    rating: float = Field(ge=0, le=5)
    is_active: bool = True
    opening_hours: Optional[OpeningHours] = None
    tags: list[str] = []
    owner: str
    established: str
    seating_capacity: int = Field(ge=0)
    delivery_available: bool = False
    category_ids: list[int] = []


class RestaurantCreate(RestaurantBase):
    pass


class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    cuisine: Optional[str] = None
    address: Optional[Address] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    rating: Optional[float] = Field(default=None, ge=0, le=5)
    is_active: Optional[bool] = None
    opening_hours: Optional[OpeningHours] = None
    tags: Optional[list[str]] = None
    owner: Optional[str] = None
    established: Optional[str] = None
    seating_capacity: Optional[int] = Field(default=None, ge=0)
    delivery_available: Optional[bool] = None
    category_ids: Optional[list[int]] = None


class Restaurant(RestaurantBase):
    id: int


# ──────────────────────────── Category ──────────────────────────

class CategoryBase(BaseModel):
    name: str
    description: str
    image_url: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None


class Category(CategoryBase):
    id: int


# ──────────────────────────── Menu ──────────────────────────────

class MenuBase(BaseModel):
    restaurant_id: int
    name: str
    description: str
    price: float = Field(ge=0)
    currency: str = "USD"
    category: str
    is_vegetarian: bool = False
    is_vegan: bool = False
    is_gluten_free: bool = False
    spice_level: SpiceLevel = SpiceLevel.none
    calories: int = Field(ge=0)
    preparation_time_minutes: int = Field(ge=0)
    image_url: Optional[str] = None
    ingredients: list[str] = []
    allergens: list[str] = []
    is_available: bool = True


class MenuCreate(MenuBase):
    pass


class MenuUpdate(BaseModel):
    restaurant_id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, ge=0)
    currency: Optional[str] = None
    category: Optional[str] = None
    is_vegetarian: Optional[bool] = None
    is_vegan: Optional[bool] = None
    is_gluten_free: Optional[bool] = None
    spice_level: Optional[SpiceLevel] = None
    calories: Optional[int] = Field(default=None, ge=0)
    preparation_time_minutes: Optional[int] = Field(default=None, ge=0)
    image_url: Optional[str] = None
    ingredients: Optional[list[str]] = None
    allergens: Optional[list[str]] = None
    is_available: Optional[bool] = None


class Menu(MenuBase):
    id: int


# ──────────────────────────── Customer ──────────────────────────

class CustomerPreferences(BaseModel):
    dietary: list[str] = []
    favorite_cuisines: list[str] = []
    spice_tolerance: str = "medium"
    allergies: list[str] = []


class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: str
    address: Address
    date_of_birth: str
    registered_at: str
    is_premium: bool = False
    loyalty_points: int = Field(ge=0, default=0)
    preferences: Optional[CustomerPreferences] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Address] = None
    date_of_birth: Optional[str] = None
    is_premium: Optional[bool] = None
    loyalty_points: Optional[int] = Field(default=None, ge=0)
    preferences: Optional[CustomerPreferences] = None


class CustomerPreferencesUpdate(BaseModel):
    dietary: Optional[list[str]] = None
    favorite_cuisines: Optional[list[str]] = None
    spice_tolerance: Optional[str] = None
    allergies: Optional[list[str]] = None


class LoyaltyPointsUpdate(BaseModel):
    points: int = Field(description="Positive to add, negative to redeem")


class Customer(CustomerBase):
    id: int


# ──────────────────────────── Order ─────────────────────────────

class OrderItem(BaseModel):
    menu_id: int
    quantity: int = Field(ge=1)
    unit_price: float = Field(ge=0)
    special_instructions: Optional[str] = None


class DeliveryAddress(BaseModel):
    street: str
    city: str
    state: str
    zip: str


class OrderBase(BaseModel):
    customer_id: int
    restaurant_id: int
    items: list[OrderItem]
    subtotal: float = Field(ge=0)
    tax: float = Field(ge=0)
    delivery_fee: float = Field(ge=0, default=0)
    tip: float = Field(ge=0, default=0)
    total: float = Field(ge=0)
    status: OrderStatus = OrderStatus.pending
    payment_method: PaymentMethod
    order_type: OrderType
    ordered_at: str
    estimated_delivery: Optional[str] = None
    delivered_at: Optional[str] = None
    delivery_address: Optional[DeliveryAddress] = None


class OrderCreate(BaseModel):
    customer_id: int
    restaurant_id: int
    items: list[OrderItem]
    payment_method: PaymentMethod
    order_type: OrderType
    tip: float = Field(ge=0, default=0)
    delivery_address: Optional[DeliveryAddress] = None


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class Order(OrderBase):
    id: int


# ──────────────────────────── Review ────────────────────────────

class ReviewBase(BaseModel):
    customer_id: int
    restaurant_id: int
    order_id: Optional[int] = None
    rating: int = Field(ge=1, le=5)
    title: str
    comment: str
    food_rating: int = Field(ge=1, le=5)
    service_rating: int = Field(ge=1, le=5)
    delivery_rating: Optional[int] = Field(default=None, ge=1, le=5)
    created_at: str
    updated_at: Optional[str] = None
    is_verified_purchase: bool = False
    helpful_count: int = Field(ge=0, default=0)
    images: list[str] = []


class ReviewCreate(BaseModel):
    customer_id: int
    restaurant_id: int
    order_id: Optional[int] = None
    rating: int = Field(ge=1, le=5)
    title: str
    comment: str
    food_rating: int = Field(ge=1, le=5)
    service_rating: int = Field(ge=1, le=5)
    delivery_rating: Optional[int] = Field(default=None, ge=1, le=5)
    images: list[str] = []


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    title: Optional[str] = None
    comment: Optional[str] = None
    food_rating: Optional[int] = Field(default=None, ge=1, le=5)
    service_rating: Optional[int] = Field(default=None, ge=1, le=5)
    delivery_rating: Optional[int] = Field(default=None, ge=1, le=5)
    images: Optional[list[str]] = None


class Review(ReviewBase):
    id: int
