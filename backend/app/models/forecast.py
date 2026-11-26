from datetime import date, datetime, timezone
from sqlalchemy import Integer, Float, String, ForeignKey, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class ForecastHistory(Base):
    __tablename__ = "forecast_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    food_item_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("food_items.id", ondelete="CASCADE"), nullable=False, index=True
    )
    forecast_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    forecast_horizon: Mapped[str] = mapped_column(String(50), nullable=False)  # 'daily' or 'weekly'
    predicted_quantity: Mapped[float] = mapped_column(Float, nullable=False)
    recommended_prep_quantity: Mapped[float] = mapped_column(Float, nullable=False)
    model_identifier: Mapped[str] = mapped_column(String(100), default="ml_phase6_interface", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    food_item: Mapped["FoodItem"] = relationship("FoodItem", back_populates="forecast_history")

