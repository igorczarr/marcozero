import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    SmallInteger,
    String,
    Text,
    Boolean,
    Numeric,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from database.models import Base, User


# =====================================================================
# 5.1 CONTEÚDO VERSIONADO (Editável sem deploy)
# =====================================================================

class CheckupQuestionnaire(Base):
    __tablename__ = "checkup_questionnaires"

    id = Column(Integer, primary_key=True, autoincrement=True)
    version = Column(Integer, unique=True, nullable=False)
    status = Column(String(20), nullable=False, default="draft")  # draft, active, retired
    title = Column(Text, nullable=False)
    engine_version = Column(String(20), nullable=False, default="1")
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        CheckConstraint("status IN ('draft', 'active', 'retired')", name="ck_checkup_questionnaires_status"),
    )

    dimensions = relationship("CheckupDimension", back_populates="questionnaire", cascade="all, delete-orphan", order_by="CheckupDimension.position")
    questions = relationship("CheckupQuestion", back_populates="questionnaire", cascade="all, delete-orphan", order_by="CheckupQuestion.position")
    bands = relationship("CheckupBand", back_populates="questionnaire", cascade="all, delete-orphan")
    findings = relationship("CheckupFinding", back_populates="questionnaire", cascade="all, delete-orphan")


class CheckupDimension(Base):
    __tablename__ = "checkup_dimensions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    questionnaire_id = Column(Integer, ForeignKey("checkup_questionnaires.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(20), nullable=False)  # DEST, OFER, PASS, PROV, IDEN, MEDI, CONT
    name = Column(Text, nullable=False)
    weight = Column(Numeric(5, 4), nullable=False)
    position = Column(SmallInteger, nullable=False)
    mission_code = Column(Text, nullable=True)

    __table_args__ = (
        UniqueConstraint("questionnaire_id", "code", name="uq_checkup_dim_questionnaire_code"),
        CheckConstraint("weight > 0 AND weight <= 1", name="ck_checkup_dimension_weight"),
    )

    questionnaire = relationship("CheckupQuestionnaire", back_populates="dimensions")
    questions = relationship("CheckupQuestion", back_populates="dimension")
    findings = relationship("CheckupFinding", back_populates="dimension", cascade="all, delete-orphan")


class CheckupQuestion(Base):
    __tablename__ = "checkup_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    questionnaire_id = Column(Integer, ForeignKey("checkup_questionnaires.id", ondelete="CASCADE"), nullable=False)
    dimension_id = Column(Integer, ForeignKey("checkup_dimensions.id"), nullable=True)
    code = Column(String(20), nullable=False)  # P1, P2, S1...S7
    kind = Column(String(20), nullable=False)  # profile, scored
    prompt = Column(Text, nullable=False)
    help_text = Column(Text, nullable=True)
    position = Column(SmallInteger, nullable=False)
    required = Column(Boolean, nullable=False, default=True)

    __table_args__ = (
        UniqueConstraint("questionnaire_id", "code", name="uq_checkup_question_questionnaire_code"),
        CheckConstraint("kind IN ('profile', 'scored')", name="ck_checkup_questions_kind"),
        CheckConstraint("((kind = 'scored') = (dimension_id IS NOT NULL))", name="ck_checkup_questions_dimension_required"),
    )

    questionnaire = relationship("CheckupQuestionnaire", back_populates="questions")
    dimension = relationship("CheckupDimension", back_populates="questions")
    options = relationship("CheckupOption", back_populates="question", cascade="all, delete-orphan", order_by="CheckupOption.position")


class CheckupOption(Base):
    __tablename__ = "checkup_options"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question_id = Column(Integer, ForeignKey("checkup_questions.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(10), nullable=False)  # a, b, c, d
    label = Column(Text, nullable=False)
    value = Column(SmallInteger, nullable=True)  # 0 to 3 for scored, NULL for profile
    is_unknown = Column(Boolean, nullable=False, default=False)
    tag = Column(Text, nullable=True)  # specialist, contact_whatsapp, etc.
    position = Column(SmallInteger, nullable=False)

    __table_args__ = (
        UniqueConstraint("question_id", "code", name="uq_checkup_option_question_code"),
        CheckConstraint("value IS NULL OR (value BETWEEN 0 AND 3)", name="ck_checkup_option_value_range"),
    )

    question = relationship("CheckupQuestion", back_populates="options")


class CheckupBand(Base):
    __tablename__ = "checkup_bands"

    id = Column(Integer, primary_key=True, autoincrement=True)
    questionnaire_id = Column(Integer, ForeignKey("checkup_questionnaires.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(20), nullable=False)  # base, building, solid, mature
    label = Column(Text, nullable=False)
    min_score = Column(SmallInteger, nullable=False)
    max_score = Column(SmallInteger, nullable=False)
    summary = Column(Text, nullable=False)
    cta_text = Column(Text, nullable=False)

    __table_args__ = (
        UniqueConstraint("questionnaire_id", "code", name="uq_checkup_band_questionnaire_code"),
        CheckConstraint("min_score <= max_score", name="ck_checkup_band_min_max"),
    )

    questionnaire = relationship("CheckupQuestionnaire", back_populates="bands")


class CheckupFinding(Base):
    __tablename__ = "checkup_findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    questionnaire_id = Column(Integer, ForeignKey("checkup_questionnaires.id", ondelete="CASCADE"), nullable=False)
    dimension_id = Column(Integer, ForeignKey("checkup_dimensions.id", ondelete="CASCADE"), nullable=False)
    level = Column(String(10), nullable=False)  # low, mid, high
    body = Column(Text, nullable=False)
    first_step = Column(Text, nullable=False)

    __table_args__ = (
        UniqueConstraint("dimension_id", "level", name="uq_checkup_finding_dimension_level"),
        CheckConstraint("level IN ('low', 'mid', 'high')", name="ck_checkup_finding_level"),
    )

    questionnaire = relationship("CheckupQuestionnaire", back_populates="findings")
    dimension = relationship("CheckupDimension", back_populates="findings")


# =====================================================================
# 5.2 PESSOAS E CONSENTIMENTO
# =====================================================================

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    email = Column(Text, nullable=False)
    whatsapp_e164 = Column(Text, nullable=True)
    instagram_handle = Column(Text, nullable=True)
    name = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="active")  # active, unsubscribed, erased
    email_verified_at = Column(DateTime(timezone=True), nullable=True)
    first_source = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        CheckConstraint("status IN ('active', 'unsubscribed', 'erased')", name="ck_contacts_status"),
        Index("uq_contacts_email", "email", unique=True),
    )

    consent_logs = relationship("ConsentLog", back_populates="contact")
    sessions = relationship("CheckupSession", back_populates="contact")


class ConsentLog(Base):
    __tablename__ = "consent_logs"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    contact_id = Column(BigInteger, ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("checkup_sessions.id", ondelete="SET NULL"), nullable=True)
    purpose = Column(Text, nullable=False)  # report_delivery, marketing_email, marketing_whatsapp, product_contact
    granted = Column(Boolean, nullable=False)
    shown_text = Column(Text, nullable=False)
    text_version = Column(Text, nullable=False)
    policy_version = Column(Text, nullable=False)
    ip_hash = Column(Text, nullable=True)
    user_agent = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        CheckConstraint("purpose IN ('report_delivery', 'marketing_email', 'marketing_whatsapp', 'product_contact')", name="ck_consent_logs_purpose"),
        Index("ix_consent_contact_purpose", "contact_id", "purpose", "created_at"),
    )

    contact = relationship("Contact", back_populates="consent_logs")


# =====================================================================
# 5.3 EXECUÇÃO DO CHECK-UP
# =====================================================================

class CheckupSession(Base):
    __tablename__ = "checkup_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    public_token = Column(Text, unique=True, nullable=False)
    questionnaire_id = Column(Integer, ForeignKey("checkup_questionnaires.id"), nullable=False)
    contact_id = Column(BigInteger, ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(20), nullable=False, default="started")  # started, completed, abandoned
    started_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    last_activity_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime(timezone=True), nullable=True)

    utm_source = Column(Text, nullable=True)
    utm_medium = Column(Text, nullable=True)
    utm_campaign = Column(Text, nullable=True)
    utm_content = Column(Text, nullable=True)
    utm_term = Column(Text, nullable=True)
    referrer = Column(Text, nullable=True)
    landing_path = Column(Text, nullable=True)
    ip_hash = Column(Text, nullable=True)
    ua_family = Column(Text, nullable=True)
    device_class = Column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("status IN ('started', 'completed', 'abandoned')", name="ck_checkup_sessions_status"),
        CheckConstraint("device_class IS NULL OR device_class IN ('mobile', 'desktop', 'tablet', 'unknown')", name="ck_checkup_sessions_device_class"),
        Index("ix_checkup_sessions_contact", "contact_id"),
        Index("ix_checkup_sessions_started", "started_at"),
    )

    contact = relationship("Contact", back_populates="sessions")
    questionnaire = relationship("CheckupQuestionnaire")
    answers = relationship("CheckupAnswer", back_populates="session", cascade="all, delete-orphan")
    result = relationship("CheckupResult", back_populates="session", uselist=False, cascade="all, delete-orphan")
    events = relationship("CheckupEvent", back_populates="session", cascade="all, delete-orphan")


class CheckupAnswer(Base):
    __tablename__ = "checkup_answers"

    session_id = Column(UUID(as_uuid=True), ForeignKey("checkup_sessions.id", ondelete="CASCADE"), primary_key=True)
    question_id = Column(Integer, ForeignKey("checkup_questions.id"), primary_key=True)
    option_id = Column(Integer, ForeignKey("checkup_options.id"), nullable=False)
    answered_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    time_spent_ms = Column(Integer, nullable=True)

    session = relationship("CheckupSession", back_populates="answers")
    question = relationship("CheckupQuestion")
    option = relationship("CheckupOption")


class CheckupResult(Base):
    __tablename__ = "checkup_results"

    session_id = Column(UUID(as_uuid=True), ForeignKey("checkup_sessions.id", ondelete="CASCADE"), primary_key=True)
    questionnaire_id = Column(Integer, ForeignKey("checkup_questionnaires.id"), nullable=False)
    engine_version = Column(Text, nullable=False, default="1")
    score_total = Column(Numeric(5, 2), nullable=False)
    band_id = Column(Integer, ForeignKey("checkup_bands.id"), nullable=False)
    dimension_scores = Column(JSONB, nullable=False)
    strengths = Column(JSONB, nullable=False)
    top_gaps = Column(JSONB, nullable=False)
    unknown_count = Column(SmallInteger, nullable=False, default=0)
    profile = Column(JSONB, nullable=False, default=dict)
    computed_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        CheckConstraint("score_total BETWEEN 0 AND 100", name="ck_checkup_results_score_total"),
        Index("ix_checkup_results_q_score", "questionnaire_id", "score_total"),
    )

    session = relationship("CheckupSession", back_populates="result")
    questionnaire = relationship("CheckupQuestionnaire")
    band = relationship("CheckupBand")


class CheckupEvent(Base):
    __tablename__ = "checkup_events"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("checkup_sessions.id", ondelete="CASCADE"), nullable=True)
    event_name = Column(Text, nullable=False)
    params = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("ix_checkup_events_session", "session_id", "created_at"),
        Index("ix_checkup_events_name", "event_name", "created_at"),
    )

    session = relationship("CheckupSession", back_populates="events")


# =====================================================================
# 5.4 ATRIBUIÇÃO DA COMPRA AO CHECK-UP
# =====================================================================

class CheckupConversion(Base):
    __tablename__ = "checkup_conversions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("checkup_sessions.id"), nullable=False)
    contact_id = Column(BigInteger, ForeignKey("contacts.id"), nullable=True)
    subscription_id = Column(Integer, nullable=True)
    method = Column(Text, nullable=False)  # external_reference, email_match, manual
    converted_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        CheckConstraint("method IN ('external_reference', 'email_match', 'manual')", name="ck_checkup_conversions_method"),
        UniqueConstraint("session_id", "subscription_id", name="uq_checkup_conversions_session_subscription"),
    )
