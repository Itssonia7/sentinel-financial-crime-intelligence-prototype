"""
SENTINEL - FastAPI Application

Available modules:
1. Health
2. Dashboard overview
3. Fraud alerts
4. Transaction investigation
5. Drift and change monitoring
"""

from fastapi import FastAPI, HTTPException, Query

from fastapi.middleware.cors import CORSMiddleware

from app.services.investigation_service import (
    InvestigationService
)

from app.services.monitoring_service import (
    MonitoringService
)


# --------------------------------------------------
# 1. Application
# --------------------------------------------------

app = FastAPI(

    title="SENTINEL Financial Crime Intelligence",

    description=(
        "Adaptive Financial Crime Intelligence Prototype"
    ),

    version="0.2.0"

)


# --------------------------------------------------
# 2. CORS
# --------------------------------------------------

app.add_middleware(

    CORSMiddleware,

    allow_origins=[

        "http://localhost:5173",

        "http://127.0.0.1:5173"

    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]

)


# --------------------------------------------------
# 3. Initialize services lazily
# --------------------------------------------------

_investigation_service = None

_monitoring_service = None


def get_investigation_service():

    global _investigation_service

    if _investigation_service is None:

        _investigation_service = InvestigationService()

    return _investigation_service


def get_monitoring_service():

    global _monitoring_service

    if _monitoring_service is None:

        _monitoring_service = MonitoringService()

    return _monitoring_service


# --------------------------------------------------
# 4. Health
# --------------------------------------------------

@app.get("/health")

def health():

    return {

        "status": "online",

        "application": "SENTINEL",

        "version": "0.2.0"

    }


# --------------------------------------------------
# 5. Dashboard overview
# --------------------------------------------------

@app.get("/api/overview")

def overview():

    try:

        return get_investigation_service().get_overview()

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# --------------------------------------------------
# 6. Fraud alerts
# --------------------------------------------------

@app.get("/api/alerts")

def alerts(

    limit: int = Query(
        20,
        ge=1,
        le=100
    ),

    offset: int = Query(
        0,
        ge=0
    )

):

    try:

        return get_investigation_service().get_alerts(
            limit=limit,
            offset=offset
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# --------------------------------------------------
# 7. Investigation
# --------------------------------------------------

@app.get("/api/investigations/{transaction_id}")

def investigate(transaction_id: str):

    try:

        return get_investigation_service().get_investigation(
            transaction_id
        )

    except KeyError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# --------------------------------------------------
# 8. Drift and change monitoring
# --------------------------------------------------

@app.get("/api/monitoring/summary")

def monitoring_summary():

    try:

        return get_monitoring_service().get_summary()

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )