"""
Engineer feedback / corrections used by the Learner Agent for continuous learning.
"""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class Feedback(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    incident_id: int = Field(foreign_key="incident.id")

    was_diagnosis_correct: bool
    corrected_root_cause: Optional[str] = None
    chosen_remediation_id: Optional[int] = Field(default=None, foreign_key="remediationoption.id")
    comment: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)

    incident: Optional["Incident"] = Relationship(back_populates="feedback_entries")
