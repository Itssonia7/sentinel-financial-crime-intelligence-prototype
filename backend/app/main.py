"""
SENTINEL - FastAPI Application

Exposes:
- Health endpoint
- Dashboard overview
- Fraud alerts
- Transaction investigation
"""

from fastapi import FastAPI, HTTPException, Query

from fastapi.middleware.cors import CORSMiddleware

from app.services.investigation_service import (
    InvestigationService
)


# --------------------------------------------------
# 1. Application
# --------------------------------------------------

app = FastAPI(

    title="SENTINEL Financial Crime Intelligence",

    description=(
        "Adaptive Financial Crime Intelligence Prototype"
    ),

    version="0.1.0"

)


# --------------------------------------------------
# 2. CORS configuration
# --------------------------------------------------

app.add_middleware(

    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]

)


# --------------------------------------------------
# 3. Initialize service lazily
# --------------------------------------------------

_service = None


def get_service():

    global _service

    if _service is None:

        _service = InvestigationService()

    return _service


# --------------------------------------------------
# 4. Health check
# --------------------------------------------------

@app.get("/health")

def health():

    return {

        "status": "online",

        "application": "SENTINEL",

        "version": "0.1.0"

    }


# --------------------------------------------------
# 5. Dashboard overview
# --------------------------------------------------

@app.get("/api/overview")

def overview():

    try:

        return get_service().get_overview()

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

        return get_service().get_alerts(
            limit=limit,
            offset=offset
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# --------------------------------------------------
# 7. Transaction investigation
# --------------------------------------------------

@app.get("/api/investigations/{transaction_id}")

def investigate(transaction_id: str):

    try:

        return get_service().get_investigation(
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