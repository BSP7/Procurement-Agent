from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB

from app.db.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)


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
