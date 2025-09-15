# main.py
from fastapi import FastAPI
from app.database import engine, SessionLocal
from app import models
from app.seed import seed_parking_spots
from fastapi.middleware.cors import CORSMiddleware
from routers import residents, visitors, guards, deliveries, parking, alerts

models.Base.metadata.create_all(bind=engine)


app = FastAPI()

# Seed spots at startup
@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    try:
        seed_parking_spots(db, total_spots=20)
    finally:
        db.close()


# -----------------------------
# Enable CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # Allow all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],        # Allow all HTTP methods (GET, POST, OPTIONS, etc.)
    allow_headers=["*"],        # Allow all headers
)

# -----------------------------
# Routers
# -----------------------------
# app.include_router(residents.router, prefix="/residents")
# app.include_router(visitors.router, prefix="/visitors")
# app.include_router(guards.router, prefix="/guards")

app.include_router(residents.router, prefix="/residents", tags=["Residents"])
app.include_router(visitors.router, prefix="/visitors", tags=["Visitors"])
app.include_router(guards.router, prefix="/guards", tags=["Guards"])
app.include_router(deliveries.router, prefix="/deliveries", tags=["Deliveries"])
app.include_router(parking.router, prefix="/parking", tags=["Parking"])
app.include_router(alerts.router, prefix="/alerts", tags=["Emergency Alerts"])





# from fastapi import FastAPI
# from routers import residents, visitors, guards

# app = FastAPI(title="Smart Visitor Management System")

# app.include_router(residents.router)
# app.include_router(visitors.router)
# app.include_router(guards.router)

# @app.get("/")
# def root():
#     return {"message": "Welcome to Smart Visitor Management System"}
