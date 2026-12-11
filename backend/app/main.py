from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .routes import auth, patients, doctors, appointments, medicines, orders, prescriptions, payments, admin

app = FastAPI(title=settings.app_name, version="1.0.0",
              description="Healthcare appointments and pharmacy ordering API")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

for route in (auth.router, patients.router, doctors.router, appointments.router,
              medicines.router, orders.router, prescriptions.router, payments.router, admin.router):
    app.include_router(route, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok", "service": "MediCare360"}
