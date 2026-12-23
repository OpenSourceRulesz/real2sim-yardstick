"""Adapter for scenes already in canonical JSON (synthetic / reference set)."""
import json
from .base import Adapter, file_hash

class CanonicalJSONAdapter(Adapter):
    name = "canonical_json"
    def load(self, path):
        scene = json.loads(open(path).read())
        scene.setdefault("output_hash", file_hash(path))
        return scene
