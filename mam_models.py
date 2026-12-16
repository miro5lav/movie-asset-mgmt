"""Asset hierarchy and version-lineage model."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Project:
    name: str


@dataclass(frozen=True)
class Sequence:
    name: str
    project: Project


@dataclass(frozen=True)
class Scene:
    name: str
    sequence: Sequence


@dataclass(frozen=True)
class Shot:
    name: str
    scene: Scene


@dataclass(frozen=True)
class Asset:
    asset_id: str
    shot: Shot

    @property
    def hierarchy(self) -> tuple[str, str, str, str]:
        """(project, sequence, scene, shot) path components."""
        shot = self.shot
        return (shot.scene.sequence.project.name, shot.scene.sequence.name, shot.scene.name, shot.name)


@dataclass(frozen=True)
class AssetVersion:
    asset: Asset
    number: int

    @property
    def label(self) -> str:
        return f"v{self.number:03d}"


@dataclass(frozen=True)
class LineageNode:
    node_id: str
    stage: str


@dataclass
class LineageGraph:
    nodes: dict[str, LineageNode] = field(default_factory=dict)
    edges: list[tuple[str, str]] = field(default_factory=list)

    def add(self, node: LineageNode, parent: str | None = None) -> None:
        if node.node_id in self.nodes:
            raise ValueError(f"Lineage node already exists: {node.node_id}")
        if parent is not None and parent not in self.nodes:
            raise ValueError(f"Unknown lineage parent: {parent}")
        self.nodes[node.node_id] = node
        if parent is not
