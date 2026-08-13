from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB

from app.db.database import Base


class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="Requester")
    tenant_id = Column(Integer, ForeignKey("tenants.id"))
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Vendor(Base):
    __tablename__ = "vendors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    category = Column(String)
    rating = Column(Float)
    reliability_score = Column(Float)
    lead_time_days = Column(Integer)
    certifications = Column(String)


class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"
    id = Column(String, primary_key=True, index=True)  # UUID
    tenant_id = Column(Integer, ForeignKey("tenants.id"))
    requester_id = Column(Integer, ForeignKey("users.id"))
    original_request = Column(String)
    current_status = Column(String)
    state_json = Column(JSON().with_variant(JSONB, "postgresql"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AgentExecution(Base):
    __tablename__ = "agent_executions"
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(String, ForeignKey("workflow_executions.id"))
    agent_name = Column(String)
    input_state = Column(JSON().with_variant(JSONB, "postgresql"))
    output_state = Column(JSON().with_variant(JSONB, "postgresql"))
    execution_time = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class ToolCall(Base):
    __tablename__ = "tool_calls"
    id = Column(Integer, primary_key=True, index=True)
    execution_id = Column(Integer, ForeignKey("agent_executions.id"))
    tool_name = Column(String)
    args = Column(JSON().with_variant(JSONB, "postgresql"))
    result = Column(JSON().with_variant(JSONB, "postgresql"))
    latency = Column(Float)


class EventLog(Base):
    __tablename__ = "event_logs"
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(String, ForeignKey("workflow_executions.id"))
    event_type = Column(String)
    payload = Column(JSON().with_variant(JSONB, "postgresql"))
    timestamp = Column(DateTime, default=datetime.utcnow)


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    id = Column(Integer, primary_key=True, index=True)
    po_number = Column(String, unique=True, index=True)
    workflow_id = Column(String, ForeignKey("workflow_executions.id"))
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    amount = Column(Float)
    pdf_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class BillingRecord(Base):
    __tablename__ = "billing_records"
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(String, index=True)
    workflow_id = Column(String, ForeignKey("workflow_executions.id"))
    tokens_used = Column(Integer)
    amount_usd = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class ProcurementPolicy(Base):
    __tablename__ = "procurement_policies"
    id = Column(Integer, primary_key=True, index=True)
    doc_id = Column(String, index=True)
    source_type = Column(String)
    content = Column(String)
    metadata_json = Column(JSON().with_variant(JSONB, "postgresql"))
    # In Postgres this uses Vector(768) (for Gemini text-embedding-004 / Ollama nomic-embed-text), but for SQLite fallback we use JSON
    try:
        from pgvector.sqlalchemy import Vector
        embedding = Column(JSON().with_variant(Vector(768), "postgresql"), nullable=True)
    except ImportError:
        embedding = Column(JSON().with_variant(JSONB, "postgresql"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
