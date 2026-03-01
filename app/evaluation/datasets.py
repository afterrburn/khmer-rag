"""Eval dataset management for RAGAS evaluation."""

import json
from pathlib import Path

from pydantic import BaseModel


class EvalItem(BaseModel):
    question: str
    ground_truth: str | None = None


class EvalDataset(BaseModel):
    items: list[EvalItem]

    @classmethod
    def from_json(cls, path: str | Path) -> "EvalDataset":
        with open(path) as f:
            data = json.load(f)
        return cls(items=[EvalItem(**item) for item in data])

    def to_json(self, path: str | Path) -> None:
        with open(path, "w") as f:
            json.dump([item.model_dump() for item in self.items], f, ensure_ascii=False, indent=2)
