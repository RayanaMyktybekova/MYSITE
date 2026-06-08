from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from mysite.database.db import SessionLocal
from mysite.database.models import MapIssue, User, IssueCategory
from mysite.api.auth import get_current_user
router = APIRouter(prefix="/map", tags=["Interactive Map"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/issues", status_code=status.HTTP_201_CREATED)
async def report_issue(
        title: str,
        description: str,
        latitude: float,
        longitude: float,
        category: IssueCategory = IssueCategory.OTHER,
        image: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    new_issue = MapIssue(
        title=title,
        description=description,
        latitude=latitude,
        longitude=longitude,
        category=category,
        image=image,
        reporter_id=current_user.id,
        is_resolved=False
    )
    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    return new_issue


@router.get("/issues")
async def get_map_issues(
        category: Optional[IssueCategory] = None,
        include_resolved: bool = False,
        db: Session = Depends(get_db)
):
    query = db.query(MapIssue)

    if not include_resolved:
        query = query.filter(MapIssue.is_resolved == False)

    if category:
        query = query.filter(MapIssue.category == category)

    return query.all()


@router.patch("/issues/{issue_id}/resolve")
async def resolve_issue(
        issue_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    issue = db.query(MapIssue).filter(MapIssue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Маселе табылган жок!")

    if issue.is_resolved:
        raise HTTPException(status_code=400, detail="Бул маселе буга чейин эле чечилген!")

    issue.is_resolved = True
    db.commit()
    db.refresh(issue)
    return {"message": "Маселе чечилди деп белгиленди!", "issue": issue}


@router.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_issue(
        issue_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    issue = db.query(MapIssue).filter(MapIssue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Маселе табылган жок!")

    if issue.reporter_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Бул чекитти өчүрүүгө сизде укук жок!")

    db.delete(issue)
    db.commit()
    return {"message": "Маселе өчүрүлдү"}
