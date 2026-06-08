from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from mysite.database.db import SessionLocal
from mysite.database.models import HelpRequest, User, RequestStatus, RequestCategory, UrgencyLevel
from mysite.api.auth import get_current_user
router = APIRouter(prefix="/requests", tags=["Help Requests"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_request(
        title: str,
        description: str,
        category: RequestCategory,
        urgency: UrgencyLevel = UrgencyLevel.MEDIUM,
        location: Optional[str] = None,
        image: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    new_request = HelpRequest(
        title=title,
        description=description,
        category=category,
        urgency=urgency,
        location=location,
        image=image,
        author_id=current_user.id,
        status=RequestStatus.OPEN
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request


@router.get("/")
async def get_all_requests(
        category: Optional[RequestCategory] = None,
        urgency: Optional[UrgencyLevel] = None,
        db: Session = Depends(get_db)
):
    query = db.query(HelpRequest).filter(HelpRequest.status == RequestStatus.OPEN)

    if category:
        query = query.filter(HelpRequest.category == category)
    if urgency:
        query = query.filter(HelpRequest.urgency == urgency)

    return query.order_by(HelpRequest.created_at.desc()).all()


@router.get("/{request_id}")
async def get_request_by_id(request_id: int, db: Session = Depends(get_db)):
    help_request = db.query(HelpRequest).filter(HelpRequest.id == request_id).first()
    if not help_request:
        raise HTTPException(status_code=404, detail="Мындай сурам табылган жок!")
    return help_request


@router.post("/{request_id}/accept")
async def accept_request(
        request_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    help_request = db.query(HelpRequest).filter(HelpRequest.id == request_id).first()
    if not help_request:
        raise HTTPException(status_code=404, detail="Сурам табылган жок!")

    if help_request.status != RequestStatus.OPEN:
        raise HTTPException(status_code=400, detail="Бул сурам ачык эмес же башка волонтер алып койгон!")

    if help_request.author_id == current_user.id:
        raise HTTPException(status_code=400, detail="Өзүңүздүн сурамыңызга өзүңүз волонтер боло албайсыз!")

    help_request.volunteer_id = current_user.id
    help_request.status = RequestStatus.IN_PROGRESS
    db.commit()
    db.refresh(help_request)
    return {"message": "Сиз волонтер болуп бекитилдиңиз!", "request": help_request}


@router.post("/{request_id}/complete")
async def complete_request(
        request_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    help_request = db.query(HelpRequest).filter(HelpRequest.id == request_id).first()
    if not help_request:
        raise HTTPException(status_code=404, detail="Сурам табылган жок!")

    if help_request.author_id != current_user.id and help_request.volunteer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Бул сурамдын статусун өзгөртүүгө укугуңуз жок!")

    if help_request.status != RequestStatus.IN_PROGRESS:
        raise HTTPException(status_code=400, detail="Сурам азыр аткарылуу процессинде эмес!")

    help_request.status = RequestStatus.DONE
    db.commit()
    db.refresh(help_request)
    return {"message": "Жардам ийгиликтүү көрсөтүлдү!", "request": help_request}


# 6. СУРАМДЫ ӨЧҮРҮҮ
@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_request(
        request_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    help_request = db.query(HelpRequest).filter(HelpRequest.id == request_id).first()
    if not help_request:
        raise HTTPException(status_code=404, detail="Сурам табылган жок!")

    if help_request.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Бул сурамды өчүрүүгө сизде укук жок!")

    db.delete(help_request)
    db.commit()
    return {"message": "Сурам өчүрүлдү"}
