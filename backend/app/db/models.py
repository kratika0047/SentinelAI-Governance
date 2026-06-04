from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class AgentPolicy(Base):
    __tablename__ = 'agent_policies'

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(64), unique=True, nullable=False)
    policy = Column(JSON, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class ApprovedTopology(Base):
    __tablename__ = 'approved_topologies'

    id = Column(Integer, primary_key=True, index=True)
    parent_agent_id = Column(String(64), nullable=False)
    child_agent_id = Column(String(64), nullable=False)
    allowed = Column(Boolean, default=True)

class AgentBaseline(Base):
    __tablename__ = 'agent_baselines'

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(64), nullable=False, unique=True)
    avg_calls_per_5min = Column(Integer, default=5)
    stddev_calls_per_5min = Column(Integer, default=2)
    action_embedding = Column(JSON, nullable=False, default={})

class AuditEvent(Base):
    __tablename__ = 'audit_events'

    event_id = Column(String(128), primary_key=True, index=True)
    agent_id = Column(String(64), nullable=False)
    tool_name = Column(String(128), nullable=False)
    tool_input_hash = Column(String(128), nullable=False)
    decision = Column(String(32), nullable=False)
    risk_score = Column(Integer, nullable=False)
    triggered_detectors = Column(JSON, nullable=False)
    reason = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

class AgentCapability(Base):
    __tablename__ = 'agent_capabilities'

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(64), nullable=False)
    capabilities = Column(JSON, nullable=False)
    trust_level = Column(String(32), default='standard')

