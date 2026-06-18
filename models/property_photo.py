from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import Base

class PropertyPhoto(Base):
    __tablename__ = "property_photos"

    id = Column(Integer, primary_key=True)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=False)
    file_path = Column(String(500), nullable=False)  # local path or telegram file_id
    file_id = Column(String(255), nullable=True)     # Telegram file_id for sending
    order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="photos")

    def __repr__(self):
        return f"<PropertyPhoto(id={self.id}, property_id={self.property_id})>"
