"""Adapter contract: convert a system's RAW output to canonical scene dict
without repairing it. Adapters must preserve provenance honestly:
values the source does not state become pv(None, 'unknown'), never defaults.
"""
from __future__ import annotations
import hashlib, pathlib

def file_hash(path) -> str:
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

class Adapter:
    name = "base"
    def load(self, path) -> dict:
        raise NotImplementedError
