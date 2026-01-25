from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str = Field(..., alias="stancer_payment_id")
    amount: float
    description: Optional[str] = None
    status: str
    created_on: datetime
    paid_on: Optional[datetime] = None
    sms_sent: bool = False
    email_sent: bool = False
