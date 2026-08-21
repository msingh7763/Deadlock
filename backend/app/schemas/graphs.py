from __future__ import annotations

from typing import Optional
from pydantic import BaseModel


class GraphNode(BaseModel):
    id: str
    entity: str
    state: str
    confidence: float = 1.0
    person: Optional[str] = None
    evidence_ids: list[str] = []


class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str
    confidence: float = 1.0


class RealityGraph(BaseModel):
    nodes: list[GraphNode] = []
    edges: list[GraphEdge] = []
    uncertainties: list[str] = []


class BeliefGraph(BaseModel):
    person: str
    nodes: list[GraphNode] = []
    edges: list[GraphEdge] = []


class StateGraphs(BaseModel):
    reality: RealityGraph
    beliefs: list[BeliefGraph] = []
    conflicts: list[str] = []
    uncertainties: list[str] = []
