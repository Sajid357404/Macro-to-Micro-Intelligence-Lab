"""Research Assistant, AI Trading Academy (with Hide-AI-Conclusion), and Personal Research Journal routes."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.ai.academy_content import ACADEMY_MODULES
from app.ai.gemini_client import gemini_client
from app.core.security import verify_api_access
from app.database.session import get_db
from app.forecasting.probability import ProbabilityValidationError, normalize_probabilities
from app.models.entities import (
    AIExplanation,
    HistoricalEconomicObservation,
    ResearchJournalEntry,
    UserLearningProgress,
)
from app.schemas.api_schemas import (
    AIAssistantRequest,
    HideAIHypothesisRequest,
    JournalEntryCreate,
    JournalEntryUpdate,
)
from app.utils.timezone import DEFAULT_DISPLAY_TZ, format_dual_timestamp

router = APIRouter()


@router.post("/assistant/ask", tags=["AI Assistant"], dependencies=[Depends(verify_api_access)])
async def ask_ai_assistant(payload: AIAssistantRequest, db: Session = Depends(get_db)):
    """Grounded AI Research Assistant: retrieves verified DB context & timestamps before calling Gemini."""
    recent_obs = (
        db.query(HistoricalEconomicObservation)
        .order_by(HistoricalEconomicObservation.observation_date_utc.desc())
        .limit(12)
        .all()
    )
    verified_context = {
        "instrument_focus": payload.instrument.upper(),
        "verified_macro_observations": [
            {
                "series_id": o.series_id,
                "name": o.indicator_name,
                "value": o.value,
                "unit": o.unit,
                "observation_date_utc": o.observation_date_utc.isoformat(),
                "provider": o.provider_name,
            }
            for o in recent_obs
        ],
        "note": (
            "If verified_macro_observations is empty, tell the user honestly that live macro data "
            "has not yet been synced and explain the conceptual economic mechanism without inventing numbers."
        ),
    }

    ai_resp = await gemini_client.answer_research_question(
        question=payload.question,
        instrument=payload.instrument.upper(),
        verified_context=verified_context,
    )

    if ai_resp.get("status") == "OK":
        res = ai_resp["result"]
        db.add(
            AIExplanation(
                topic=payload.question[:180],
                instrument=payload.instrument.upper(),
                user_query=payload.question,
                verified_facts_json=res.get("verified_facts", []),
                interpretation=res.get("interpretation", ""),
                alternative_explanations=res.get("alternative_explanations", []),
                uncertainty_notes=res.get("uncertainty_and_data_gaps", ""),
                sources_json=res.get("verified_facts", []),
                model_used=ai_resp.get("model_used", "gemini"),
            )
        )
        db.commit()
    return ai_resp


@router.get("/academy/modules", tags=["AI Trading Academy"])
def list_academy_modules(db: Session = Depends(get_db)):
    completed_slugs = {
        row.module_slug
        for row in db.query(UserLearningProgress).filter(UserLearningProgress.completed.is_(True)).all()
    }
    return {
        "modules": [
            {**m, "completed_by_user": m["slug"] in completed_slugs}
            for m in ACADEMY_MODULES
        ]
    }


@router.post("/academy/hide-ai-evaluate", tags=["AI Trading Academy"], dependencies=[Depends(verify_api_access)])
async def evaluate_hide_ai_conclusion(
    payload: HideAIHypothesisRequest,
    db: Session = Depends(get_db),
):
    """
    HIDE AI CONCLUSION workflow:
    1. Trader submits their own hypothesis BEFORE viewing the AI conclusion.
    2. System evaluates quality of reasoning against verified evidence.
    3. System saves progress and unlocks the reference AI conclusion for side-by-side comparison.
    """
    module = next((m for m in ACADEMY_MODULES if m["slug"] == payload.module_slug), None)
    if not module:
        raise HTTPException(status_code=404, detail="Academy module not found.")

    exercise = module["hide_ai_exercise"]
    evaluation = await gemini_client.evaluate_hide_ai_hypothesis(
        scenario_title=module["title"],
        evidence_facts=exercise["evidence_facts"],
        user_hypothesis=payload.user_hypothesis,
    )

    score = None
    if evaluation.get("result"):
        score = float(evaluation["result"].get("reasoning_quality_score", 0))

    progress = UserLearningProgress(
        module_slug=payload.module_slug,
        activity_type="HIDE_AI_HYPOTHESIS",
        user_hypothesis=payload.user_hypothesis,
        ai_feedback_json=evaluation.get("result"),
        score_pct=score,
        completed=True,
    )
    db.add(progress)
    db.commit()

    return {
        "module_slug": payload.module_slug,
        "evaluation": evaluation,
        "unlocked_reference_ai_conclusion": exercise["reference_ai_conclusion"],
    }


@router.get("/journal/entries", tags=["Personal Research Journal"])
def list_journal_entries(
    instrument: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    tz: str = Query(default=DEFAULT_DISPLAY_TZ),
    db: Session = Depends(get_db),
):
    q = db.query(ResearchJournalEntry)
    if instrument:
        q = q.filter(ResearchJournalEntry.instrument == instrument.upper())
    entries = q.order_by(ResearchJournalEntry.entry_date_utc.desc()).all()
    if search:
        s = search.lower()
        entries = [
            e
            for e in entries
            if s in e.macro_thesis.lower()
            or s in e.market_conditions.lower()
            or s in e.expected_scenario.lower()
            or (e.what_i_learned and s in e.what_i_learned.lower())
        ]
    return {
        "entries": [
            {
                "id": e.id,
                "entry_date": format_dual_timestamp(e.entry_date_utc, tz),
                "instrument": e.instrument,
                "market_conditions": e.market_conditions,
                "macro_thesis": e.macro_thesis,
                "microstructure_thesis": e.microstructure_thesis,
                "expected_scenario": e.expected_scenario,
                "supporting_evidence": e.supporting_evidence,
                "contradictory_evidence": e.contradictory_evidence,
                "user_probabilities": e.user_probabilities,
                "ai_probabilities": e.ai_probabilities,
                "what_happened": e.what_happened,
                "what_i_learned": e.what_i_learned,
            }
            for e in entries
        ]
    }


@router.post("/journal/entries", tags=["Personal Research Journal"], dependencies=[Depends(verify_api_access)])
def create_journal_entry(payload: JournalEntryCreate, db: Session = Depends(get_db)):
    try:
        norm_probs = normalize_probabilities(payload.user_probabilities, expect_percent_scale=True, tolerance=1.0)
    except ProbabilityValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    entry = ResearchJournalEntry(
        instrument=payload.instrument.upper(),
        market_conditions=payload.market_conditions,
        macro_thesis=payload.macro_thesis,
        microstructure_thesis=payload.microstructure_thesis,
        expected_scenario=payload.expected_scenario,
        supporting_evidence=payload.supporting_evidence,
        contradictory_evidence=payload.contradictory_evidence,
        user_probabilities=norm_probs,
        ai_probabilities=payload.ai_probabilities,
        what_happened=payload.what_happened,
        what_i_learned=payload.what_i_learned,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"status": "CREATED", "id": entry.id, "user_probabilities": norm_probs}


@router.put("/journal/entries/{entry_id}", tags=["Personal Research Journal"], dependencies=[Depends(verify_api_access)])
def update_journal_entry(entry_id: int, payload: JournalEntryUpdate, db: Session = Depends(get_db)):
    entry = db.query(ResearchJournalEntry).filter(ResearchJournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "user_probabilities" in updates and updates["user_probabilities"] is not None:
        try:
            updates["user_probabilities"] = normalize_probabilities(
                updates["user_probabilities"], expect_percent_scale=True, tolerance=1.0
            )
        except ProbabilityValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

    for k, v in updates.items():
        setattr(entry, k, v)
    db.commit()
    return {"status": "UPDATED", "id": entry.id}


@router.delete("/journal/entries/{entry_id}", tags=["Personal Research Journal"], dependencies=[Depends(verify_api_access)])
def delete_journal_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(ResearchJournalEntry).filter(ResearchJournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found.")
    db.delete(entry)
    db.commit()
    return {"status": "DELETED", "id": entry_id}
