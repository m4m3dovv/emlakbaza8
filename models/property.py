from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Enum as SQLEnum, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .base import Base

class PropertyType(str, enum.Enum):
    BINAMANZIL = "bina_manzil"
    HEYET_EVI = "heyet_evi"
    TORPAQ = "torpaq"
    OBYEKT = "obyekt"
    VILLA = "villa"

class PropertyStatus(str, enum.Enum):
    SATILIR = "satilir"
    SATILIB = "satilib"
    ICARE_VERILIR = "icare_verilir"
    ICARE_VERILIB = "icare_verilib"
    REZERV = "rezervde"
    AKTIV_DEYIL = "aktiv_deyil"

class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String(36), unique=True, nullable=False, index=True)  # For external references
    
    # User who added
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Owner
    owner_id = Column(Integer, ForeignKey("owners.id"), nullable=False)
    
    # Type
    property_type = Column(SQLEnum(PropertyType), nullable=False)
    
    # Common location
    rayon = Column(String(80), nullable=False, index=True)
    qesebe = Column(String(80), nullable=True, index=True)
    unvan = Column(String(255), nullable=False, index=True)
    
    # General info
    otaq_sayi = Column(Integer, nullable=True)
    umumi_sahe = Column(Float, nullable=True)  # m² for apts, buildings, objects
    sot_sahe = Column(Float, nullable=True)    # For land
    hektar_sahe = Column(Float, nullable=True) # For land
    
    qiymet = Column(Float, nullable=False)  # Price in AZN
    
    # Calculated
    qiymet_per_m2 = Column(Float, nullable=True)  # Calculated for apts/objects
    qiymet_per_sot = Column(Float, nullable=True) # Calculated for land
    
    # Specific for apartment
    kompleks_adi = Column(String(120), nullable=True)
    mertbe = Column(Integer, nullable=True)
    bina_mertbe = Column(Integer, nullable=True)
    temir_veziyyeti = Column(String(50), nullable=True)
    lift = Column(Boolean, default=False)
    kupca = Column(Boolean, default=False)
    ipotek = Column(Boolean, default=False)
    
    # House specific
    torpaq_sahe = Column(Float, nullable=True)
    mertbe_sayi = Column(Integer, nullable=True)
    sened_novu = Column(String(80), nullable=True)  # For houses, land, objects
    
    # Object specific
    obyekt_novu = Column(String(80), nullable=True)
    teyinat = Column(String(80), nullable=True)
    
    # Additional
    qeyd = Column(Text, nullable=True)
    video_url = Column(String(500), nullable=True)
    
    # Status & metadata
    status = Column(SQLEnum(PropertyStatus), default=PropertyStatus.SATILIR, nullable=False)
    is_featured = Column(Boolean, default=False)
    added_by_name = Column(String(150), nullable=True)  # Denormalized for fast lookup
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    sold_at = Column(DateTime, nullable=True)
    
    # For duplicate detection
    duplicate_hash = Column(String(64), nullable=True, index=True)
    
    # Relationships
    owner_user = relationship("User", back_populates="properties")
    owner = relationship("Owner", back_populates="properties")
    photos = relationship("PropertyPhoto", back_populates="property", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="property", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Property(id={self.id}, type={self.property_type}, rayon={self.rayon}, price={self.qiymet})>"
