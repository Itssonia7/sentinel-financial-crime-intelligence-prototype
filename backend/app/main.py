from fastapi import FastAPI, HTTPException, Query

from fastapi.middleware.cors import CORSMiddleware

from app.services.investigation_service import (
    InvestigationService
)

from app.services.monitoring_service import (
    MonitoringService
)

from app.services.feedback_service import (
    FeedbackService
)

from app.schemas.feedback import FeedbackRequest


app = FastAPI(

    title="SENTINEL Financial Crime Intelligence",

    description="Adaptive Financial Crime Intelligence Prototype",

    version="0.3.0"

)


# --------------------------------------------------
# CORS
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
# Lazy service initialization
# --------------------------------------------------

_investigation_service = None

_monitoring_service = None

_feedback_service = None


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


def get_feedback_service():

    global _feedback_service

    if _feedback_service is None:

        _feedback_service = FeedbackService()

    return _feedback_service


# --------------------------------------------------
# Health
# --------------------------------------------------

@app.get("/health")

def health():

    return {

        "status": "online",

        "application": "SENTINEL",

        "version": "0.3.0"

    }


# --------------------------------------------------
# Dashboard overview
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
# Alerts
# --------------------------------------------------

@app.get("/api/alerts")

def alerts(

    limit: int = Query(20, ge=1, le=100),

    offset: int = Query(0, ge=0)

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
# Investigation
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
# Monitoring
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


# --------------------------------------------------
# Submit investigator feedback
# --------------------------------------------------

@app.post(
    "/api/cases/transactions/{transaction_id}/feedback"
)

def submit_feedback(

    transaction_id: str,

    request: FeedbackRequest

):

    try:

        return get_feedback_service().record_feedback(

            transaction_id=transaction_id,

            outcome=request.outcome,

            notes=request.notes,

            reviewer=request.reviewer

        )

    except KeyError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# --------------------------------------------------
# List reviewed cases
# --------------------------------------------------

@app.get("/api/cases")

def list_cases(

    limit: int = Query(20, ge=1, le=100),

    offset: int = Query(0, ge=0)

):

    try:

        return get_feedback_service().get_cases(
            limit=limit,
            offset=offset
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# --------------------------------------------------
# Retrieve individual case
# --------------------------------------------------

@app.get("/api/cases/{case_id}")

def get_case(case_id: int):

    try:

        return get_feedback_service().get_case(
            case_id
        )

    except KeyError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )