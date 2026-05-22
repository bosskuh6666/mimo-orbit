"""mimo_orbit — multi-agent orchestration on top of Xiaomi MiMo V2.5.

Public surface:
    Client            — thin wrapper over MiMo's OpenAI-compatible API
    BudgetTracker     — credit accounting for a single run
    Agent             — single-role agent (planner, coder, reviewer, ...)
    Pipeline          — sequential / multi-agent orchestration
    long_chain        — convenience long-chain reasoning runner
"""
from .client import Client, ClientConfig
from .budget import BudgetTracker
from .agents import Agent, AgentRole
from .pipeline import Pipeline, PipelineResult
from .long_chain import long_chain

__all__ = [
    "Client",
    "ClientConfig",
    "BudgetTracker",
    "Agent",
    "AgentRole",
    "Pipeline",
    "PipelineResult",
    "long_chain",
]
__version__ = "0.1.0"
