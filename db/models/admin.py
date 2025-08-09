from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, Text, DateTime, PrimaryKeyConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class AgentPerformance(Base):
    __tablename__ = 'agent_performance'
    agent_id = Column(String, primary_key=True)
    agent_name = Column(String, nullable=False)
    total_tasks = Column(Integer, default=0)
    successful_tasks = Column(Integer, default=0)
    failed_tasks = Column(Integer, default=0)
    avg_response_time = Column(Float, default=0.0)
    min_response_time = Column(Float, default=0.0)
    max_response_time = Column(Float, default=0.0)
    total_processing_time = Column(Float, default=0.0)
    success_rate = Column(Float, default=1.0)
    load_score = Column(Float, default=0.0)
    specialization = Column(Text)
    priority_level = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    last_execution = Column(DateTime)
    last_updated = Column(DateTime, default=func.now(), onupdate=func.now())
    created_at = Column(DateTime, default=func.now())

class OrchestrationLogs(Base):
    __tablename__ = 'orchestration_logs'
    plan_id = Column(String, primary_key=True)
    execution_id = Column(String)
    user_input = Column(Text)
    input_analysis = Column(Text)
    primary_agents = Column(Text)
    secondary_agents = Column(Text)
    execution_sequence = Column(Text)
    validation_criteria = Column(Text)
    priority = Column(Integer, default=3)
    estimated_duration = Column(Float)
    actual_duration = Column(Float)
    success_rate = Column(Float)
    total_agents_used = Column(Integer)
    complexity_score = Column(Float)
    user_satisfaction = Column(Float)
    lessons_learned = Column(Text)
    timestamp = Column(DateTime, default=func.now())

class SystemConfig(Base):
    __tablename__ = 'system_config'
    config_key = Column(String, primary_key=True)
    config_value = Column(String)
    config_type = Column(String, default='string')
    description = Column(Text)
    is_user_configurable = Column(Boolean, default=False)
    last_modified = Column(DateTime, default=func.now(), onupdate=func.now())

class SystemStats(Base):
    __tablename__ = 'system_stats'
    stat_date = Column(DateTime, primary_key=True)
    stat_key = Column(String, primary_key=True)
    stat_value = Column(Float)
    metadata = Column(Text)
    __table_args__ = (PrimaryKeyConstraint('stat_date', 'stat_key'),)

class ComponentValidations(Base):
    __tablename__ = 'component_validations'
    component_name = Column(String, primary_key=True)
    validation_type = Column(String, primary_key=True)
    is_valid = Column(Boolean)
    error_message = Column(Text)
    last_validated = Column(DateTime, default=func.now())
    __table_args__ = (PrimaryKeyConstraint('component_name', 'validation_type'),)
