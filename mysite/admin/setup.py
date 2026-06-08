from fastapi import FastAPI
from sqladmin import Admin
from mysite.database.db import engine
from .views import (
    UserProfileAdmin,
    RefreshTokenAdmin,
    HelpRequestAdmin,
    DonationAdmin,
    SkillExchangeAdmin,
    MapProblemAdmin
)


def setup_admin(shop_app: FastAPI):
    admin = Admin(app=shop_app, engine=engine)
    admin.add_view(UserProfileAdmin)
    admin.add_view(RefreshTokenAdmin)
    admin.add_view(HelpRequestAdmin)
    admin.add_view(DonationAdmin)
    admin.add_view(SkillExchangeAdmin)
    admin.add_view(MapProblemAdmin)
