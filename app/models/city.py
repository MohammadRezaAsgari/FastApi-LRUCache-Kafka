from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class City(Base):
    __tablename__ = "cities"

    name: Mapped[str] = mapped_column(String(255), primary_key=True, index=True)
    country_code: Mapped[str] = mapped_column(String(8), nullable=False, index=True)
