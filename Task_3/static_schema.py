from typing import List
from pydantic import BaseModel, Field

# --- CASE 1: Business Card ---
class BusinessCardStatic(BaseModel):
    full_name: str = Field(..., description="Name of the person")
    job_title: str = Field(..., description="Job role")
    email: str = Field(..., description="Email address")
    phone: str = Field(..., description="Phone number")
    website: str = Field(..., description="Company website URL")

# --- CASE 2: Recipe ---
class RecipeStatic(BaseModel):
    name: str = Field(..., description="Name of the dish")
    prep_time: int = Field(..., description="Preparation time in minutes")
    cook_time: int = Field(..., description="Cooking time in minutes")
    servings: int = Field(..., description="Number of servings/yield")
    ingredients: List[str] = Field(..., description="List of ingredients")

# --- CASE 3: Event Poster ---
class EventPosterStatic(BaseModel):
    title: str = Field(..., description="Event title")
    date_str: str = Field(..., description="Date text")
    time_str: str = Field(..., description="Start time text")
    ticket_price: float = Field(..., description="Price of admission")
    location: str = Field(..., description="Venue name")

# --- CASE 4: Tech Spec ---
class TechSpecStatic(BaseModel):
    model_name: str = Field(..., description="Device model")
    screen_size: float = Field(..., description="Screen size in inches")
    battery_mah: int = Field(..., description="Battery capacity in mAh")
    storage_gb: int = Field(..., description="Internal storage in GB")
    water_rating: str = Field(..., description="IP Rating")

# --- CASE 5: Traffic Ticket ---
class TrafficTicketStatic(BaseModel):
    citation_number: str = Field(..., description="Ticket ID")
    violation_code: str = Field(..., description="Legal code of violation")
    description: str = Field(..., description="Text description of offense")
    fine_amount: float = Field(..., description="Total money due")
    date: str = Field(..., description="Date of violation")