from sqladmin import ModelView
from mysite.database.models import (
    User,
    RefreshToken,
    HelpRequest,
    Donation,
    SkillExchange,
    MapIssue
)

class UserProfileAdmin(ModelView, model=User):
    column_list = [User.id, User.username, User.full_name, User.role, User.is_admin, User.created_at]
    searchable_columns = [User.username, User.email, User.full_name]


class RefreshTokenAdmin(ModelView, model=RefreshToken):
    column_list = [RefreshToken.id, RefreshToken.user_id, RefreshToken.created_at]


class HelpRequestAdmin(ModelView, model=HelpRequest):
    column_list = [HelpRequest.id, HelpRequest.title, HelpRequest.category, HelpRequest.status, HelpRequest.urgency, HelpRequest.author_id]
    searchable_columns = [HelpRequest.title, HelpRequest.description]


class DonationAdmin(ModelView, model=Donation):
    column_list = [Donation.id, Donation.title, Donation.category, Donation.is_available, Donation.donor_id]
    searchable_columns = [Donation.title, Donation.description]


class SkillExchangeAdmin(ModelView, model=SkillExchange):
    column_list = [SkillExchange.id, SkillExchange.title, SkillExchange.is_free, SkillExchange.author_id]
    searchable_columns = [SkillExchange.title, SkillExchange.offer, SkillExchange.request]


class MapProblemAdmin(ModelView, model=MapIssue):
    column_list = [MapIssue.id, MapIssue.title, MapIssue.category, MapIssue.is_resolved, MapIssue.reporter_id]
    searchable_columns = [MapIssue.title, MapIssue.description]
