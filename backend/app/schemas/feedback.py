from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FeedbackRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    outcome: Literal[
        "suspicious",
        "likely_legitimate",
        "needs_review"
    ]

    notes: str = Field(
        default="",
        max_length=2000
    )

    reviewer: str | None = Field(
        default=None,
        max_length=100
    )