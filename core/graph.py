"""
core/graph.py

Dependency graph between:
- packages
- filesystem paths
"""

from __future__ import annotations

from dataclasses import dataclass, field
from collections import defaultdict
from typing import Dict, Set


@dataclass
class DependencyGraph:

    package_to_paths: Dict[str, Set[str]] = field(default_factory=lambda: defaultdict(set))

    path_to_packages: Dict[str, Set[str]] = field(default_factory=lambda: defaultdict(set))

    def add(self, package: str, path: str):

        self.package_to_paths[package].add(path)

        self.path_to_packages[path].add(package)

    def packages_for(self, path: str) -> Set[str]:

        return self.path_to_packages.get(path, set())

    def paths_for(self, package: str) -> Set[str]:

        return self.package_to_paths.get(package, set())

    def orphan_candidates(self) -> Set[str]:

        result = set()

        for path, pkgs in self.path_to_packages.items():

            if not pkgs:

                result.add(path)

        return result
