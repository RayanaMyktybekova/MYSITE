from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from mysite.database.db import SessionLocal
from mysite.database.models import SkillExchange, User
from mysite.api.auth import get_current_user
router = APIRouter(prefix="/skills", tags=["Skill Exchange"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_skill_exchange(
        title: str,
        offer: str,
        request: str,
        is_free: bool = False,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    new_skill = SkillExchange(
        title=title,
        offer=offer,
        request=request,
        is_free=is_free,
        author_id=current_user.id
    )
    db.add(new_skill)
    db.commit()
    db.refresh(new_skill)
    return new_skill


@router.get("/")
async def get_all_skills(
        is_free: Optional[bool] = None,
        db: Session = Depends(get_db)
):
    query = db.query(SkillExchange)

    if is_free is not None:
        query = query.filter(SkillExchange.is_free == is_free)

    return query.order_by(SkillExchange.created_at.desc()).all()


@router.get("/{skill_id}")
async def get_skill_by_id(skill_id: int, db: Session = Depends(get_db)):
    skill = db.query(SkillExchange).filter(SkillExchange.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Жарнама табылган жок!")
    return skill


@router.put("/{skill_id}")
async def update_skill_exchange(
        skill_id: int,
        title: str,
        offer: str,
        request: str,
        is_free: bool,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    skill = db.query(SkillExchange).filter(SkillExchange.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Жарнама табылган жок!")

    if skill.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Бул жарыяны өзгөртүүгө сизде укук жок!")

    skill.title = title
    skill.offer = offer
    skill.request = request
    skill.is_free = is_free

    db.commit()
    db.refresh(skill)
    return skill


@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_skill_exchange(
        skill_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    skill = db.query(SkillExchange).filter(SkillExchange.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Жарнама табылган жок!")

    if skill.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Бул жарыяны өчүрүүгө сизде укук жок!")

    db.delete(skill)
    db.commit()
    return {"message": "Жарнама өчүрүлдү"}
