from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from mysite.database.models import (
    UserRole, RequestCategory, RequestStatus,
    UrgencyLevel, IssueCategory
)



class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None
    role: UserRole = UserRole.NEEDY
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    role: Optional[UserRole] = None


class UserOut(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    avatar: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}



class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None


class LoginRequest(BaseModel):
    username: str
    password: str



class HelpRequestBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    category: RequestCategory
    urgency: UrgencyLevel = UrgencyLevel.MEDIUM
    location: Optional[str] = None


class HelpRequestCreate(HelpRequestBase):
    pass


class HelpRequestUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[RequestStatus] = None
    urgency: Optional[UrgencyLevel] = None
    location: Optional[str] = None


class HelpRequestOut(HelpRequestBase):
    id: int
    status: RequestStatus
    image: Optional[str] = None
    author_id: int
    volunteer_id: Optional[int] = None
    created_at: datetime
    author: Optional[UserOut] = None

    model_config = {"from_attributes": True}



class DonationBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str
    category: Optional[str] = None
    location: Optional[str] = None


class DonationCreate(DonationBase):
    pass


class DonationOut(DonationBase):
    id: int
    is_available: bool
    image: Optional[str] = None
    donor_id: int
    donor: Optional[UserOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}



class SkillExchangeBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    offer: str = Field(..., min_length=5)
    request: str = Field(..., min_length=5)
    is_free: bool = False


class SkillExchangeCreate(SkillExchangeBase):
    pass


class SkillExchangeOut(SkillExchangeBase):
    id: int
    author_id: int
    author: Optional[UserOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}



class MapIssueBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str
    category: IssueCategory = IssueCategory.OTHER
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class MapIssueCreate(MapIssueBase):
    pass


class MapIssueOut(MapIssueBase):
    id: int
    image: Optional[str] = None
    is_resolved: bool
    reporter_id: int
    reporter: Optional[UserOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}



class MessageCreate(BaseModel):
    receiver_id: int
    content: str = Field(..., min_length=1)


class MessageOut(BaseModel):
    id: int
    content: str
    sender_id: int
    receiver_id: int
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}

class UserInputSchema(BaseModel):
    username: str
    email: str
    password: str
    full_name: str | None = None
    phone: str | None = None


class UserLoginSchema(BaseModel):
    username: str
    password: str
