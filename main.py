from fastapi import FastAPI
from mysite.admin.setup import setup_admin
from mysite.api import auth, donation, map, request, skill

app = FastAPI(title="Mysite API")

setup_admin(app)

app.include_router(auth.router, prefix="/api")
app.include_router(donation.router, prefix="/api")
app.include_router(map.router, prefix="/api")
app.include_router(request.router, prefix="/api")
app.include_router(skill.router, prefix="/api")
