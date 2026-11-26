from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class ForecastGenerateRequest(BaseModel):
    itemId: str | int  # Accepts 'item-1' or 1
    forecastDate: date
    period: str = Field("daily", pattern="^(daily|weekly)$")


class HourlyDailyBreakdown(BaseModel):
    label: str
    predictedDemand: int
    recommendedPrep: int


class ForecastResultResponse(BaseModel):
    itemId: str
    itemName: str
    forecastDate: str
    period: str
    predictedDemandServings: int
    recommendedPrepServings: int
    safetyBufferServings: int
    estimatedWasteReductionServings: int
    hourlyOrDailyBreakdown: List[HourlyDailyBreakdown]
    recommendationNote: str
    isDemoSimulation: bool = False
    modelIdentifier: str = "phase6_service_interface"
    modelVersion: Optional[str] = None
    isSyntheticData: bool = False
    planningDisclaimer: Optional[str] = None


class ForecastHistoryResponse(BaseModel):
    id: int
    food_item_id: int
    food_item_name: Optional[str] = None
    forecast_date: date
    forecast_horizon: str
    predicted_quantity: float
    recommended_prep_quantity: float
    model_identifier: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
