from pydantic import BaseModel, Field
from typing import List, Optional

class LineItems(BaseModel):
    name: str = Field(..., description="Unique identifier for the item, could be item name if item ID is not available")
    quantity: int = Field(..., gt=0, description="Quantity of the item")
    price: float = Field(..., gt=0, description="Price per unit of the item")
    
    
class Invoice(BaseModel):
    vendor_name: Optional[str] = Field(None, description="The name of the vendor or company that issues the invoice")
    invoice_id: Optional[str] = Field(None, description="Unique identifier for the invoice or invoice number")
    discount: Optional[float] = Field(None, description="Total discount applied on the invoice")
    subtotal: Optional[float] = Field(None, description="Subtotal amount before tax and discounts")
    tax_amount: Optional[float] = Field(None, description="Total tax amount applied on the invoice")
    total_amount: Optional[float] = Field(None, description="Total amount of the invoice including taxes and discounts")  
    cash: Optional[float] = Field(None, description="Indicates how much cash was payed by the customer")
    change: Optional[float] = Field(None, description="Indicates how much change was returned to the customer")  
    line_items: List[LineItems] = Field([], description="A list of individual items purchased, each with name, quantity and price per unit")