from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from mysite.database.db import SessionLocal
from mysite.database.models import Donation, User
from mysite.api.auth import get_current_user
router = APIRouter(prefix="/donations", tags=["Donations"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class DonationCreateSchema(BaseModel):
    title: str
    description: str
    category: Optional[str] = None
    location: Optional[str] = None
    image: Optional[str] = None


class DonationResponseSchema(BaseModel):
    id: int
    title: str
    description: str
    category: Optional[str]
    image: Optional[str]
    is_available: bool
    location: Optional[str]
    donor_id: int
    created_at: datetime

    class Config:
        from_attributes = True



@router.post("/", response_model=DonationResponseSchema, status_code=status.HTTP_201_CREATED)
async def create_donation(
        donation_data: DonationCreateSchema,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    db_donation = Donation(
        title=donation_data.title,
        description=donation_data.description,
        category=donation_data.category,
        location=donation_data.location,
        image=donation_data.image,
        donor_id=current_user.id,
        is_available=True
    )
    db.add(db_donation)
    db.commit()
    db.refresh(db_donation)
    return db_donation


@router.get("/", response_model=List[DonationResponseSchema])
async def get_donations(
        category: Optional[str] = None,
        db: Session = Depends(get_db)
):
    query = db.query(Donation).filter(Donation.is_available == True)

    if category:
        query = query.filter(Donation.category == category)

    return query.order_by(Donation.created_at.desc()).all()


@router.get("/{donation_id}", response_model=DonationResponseSchema)
async def get_donation_by_id(donation_id: int, db: Session = Depends(get_db)):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Мындай кулактандыруу табылган жок!")
    return donation


@router.patch("/{donation_id}/claim", response_model=DonationResponseSchema)
async def claim_donation(
        donation_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Мындай кулактандыруу табылган жок!")

    if not donation.is_available:
        raise HTTPException(status_code=400, detail="Бул буюмду башка колдонуучу ээлеп кеткен!")


    donation.is_available = False
    db.commit()
    db.refresh(donation)
    return donation


@router.delete("/{donation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_donation(
        donation_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=404, detail="Мындай кулактандыруу табылган жок!")

    if donation.donor_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Бул жарыяны өчүрүүгө сизде укук жок!")

    db.delete(donation)
    db.commit()
    return {"message": "Жарыя ийгиликтүү өчүрүлдү!"}
