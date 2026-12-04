"""
core/report.py

Structured reporting for scan results.
"""

from __future__ import annotations

from typing import List
from core.scanner import ScanResult


class Report:

    def summary(self, results: List[ScanResult]) -> dict:

        total = len(results)

        high_risk = len([r for r in results if r.score_hint >= 80])

        total_size = sum(
            r.metadata.size_bytes for r in results if r.metadata
        )

        tiers = {"confirmed": 0, "likely": 0, "unclear": 0}

        for r in results:
            tiers[r.tier] = tiers.get(r.tier, 0) + 1

        return {
            "total_items": total,
            "confirmed": tiers["confirmed"],
            "likely": tiers["likely"],
            "unclear": tiers["unclear"],
            "high_risk": high_risk,
            "total_size_bytes": total_size
        }

    def top(self, results: List[ScanResult], n: int = 20):

        return sorted(
            results,
            key=lambda r: r.score_hint,
            reverse=True
        )[:n]
