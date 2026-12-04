"""
core/safety.py

Safety layer for destructive operations.
"""

from __future__ import annotations

from pathlib import Path


class SafetyEngine:

    def __init__(self, whitelist: set[str], blacklist: set[str]):

        self.whitelist = whitelist
        self.blacklist = blacklist

    def allowed(self, path: Path, score: int, min_score: int, max_score: int) -> bool:

        name = path.name.lower()

        # hard protection
        if name in self.whitelist:
            return False

        if name in self.blacklist:
            return True

        if score < min_score:
            return False

        if score > max_score:
            return True

        return True

    def allowed_tier(self, path: Path, tier_rank: int, min_rank: int) -> bool:
        """
        Löschfreigabe anhand der Stufe (core.classify.TIER_RANK) statt eines
        Scores: erlaubt sind Einträge, deren Stufe mindestens `min_rank`
        erreicht - das ist die in der Oberfläche gewählte Anzeigestufe.
        Whitelist schlägt immer alles, Blacklist erlaubt immer.
        """

        name = path.name.lower()

        if name in self.whitelist:
            return False

        if name in self.blacklist:
            return True

        return tier_rank >= min_rank
