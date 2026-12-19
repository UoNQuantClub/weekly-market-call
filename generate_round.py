"""Reusable Weekly Market Call generator for UoN Quant Club.

Usage:
    Call create_round_directory() with the verified call date, week number,
    and round number before writing the round's README and chart.
Output structure:
    <YYYY-MM-month>/week-<N>-round-<NN>-<DD-MMM-YYYY>/
"""
import os
import sqlite3
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

NAVY, BLUE, GOLD, GREEN, RED, SLATE, TEAL, AMBER = (
    "#0F2647", "#1B3D6F", "#B59449", "#16A34A", "#DC2626", "#64748B", "#0D9488", "#D97706"
)
FEE_RT = 4.20  # 4.20% round-trip NSE fees (~2.10% per side)
MONTH_NAMES = (
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
)
MONTH_ABBREVIATIONS = (
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec",
)


def create_round_directory(
    root_dir: Path,
    call_date: date,
    week_number: int,
    round_number: int,
) -> Path:
    if not isinstance(call_date, date):
        raise TypeError("call_date must be a verified datetime.date")
    if isinstance(week_number, bool) or not isinstance(week_number, int) or week_number < 1:
        raise ValueError("week_number must be a positive integer")
    if isinstance(round_number, bool) or not isinstance(round_number, int) or round_number < 1:
        raise ValueError("round_number must be a positive integer")

    month_folder = f"{call_date.year:04d}-{call_date.month:02d}-{MONTH_NAMES[call_date.month - 1]}"
    round_folder = (
        f"week-{week_number}-round-{round_number:02d}-"
        f"{call_date.day:02d}-{MONTH_ABBREVIATIONS[call_date.month - 1]}-{call_date.year:04d}"
    )
    output_dir = Path(root_dir) / month_folder / round_folder
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def get_combined_factors(db_path: str, remove_ids: tuple) -> dict:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    ph = ",".join("?" for _ in remove_ids)
    def _fetch(is_bc: bool):
        cond = "f.event_type LIKE 'BOOTCAMP%'" if is_bc else "f.event_type NOT LIKE 'BOOTCAMP%'"
        rows = cur.execute(f"""
            SELECT m.member_id, COALESCE(SUM(f.points), 0.0)
            FROM members m
            LEFT JOIN factor_events f ON m.member_id = f.member_id AND {cond}
            WHERE m.member_id >= 'UON-QFC-2026-003' AND m.member_id NOT IN ({ph})
            GROUP BY m.member_id
        """, remove_ids).fetchall()
        mn, mx = min(r[1] for r in rows), max(r[1] for r in rows)
        denom = mx - mn if mx > mn else 1.0
        return {r[0]: (r[1] - mn) / denom for r in rows}
    fa, fb = _fetch(False), _fetch(True)
    return {k: 0.5 * (fa.get(k, 0.0) + fb.get(k, 0.0)) for k in set(fa) | set(fb)}

if __name__ == "__main__":
    print("Template ready. Import get_combined_factors() or extend for Round #02+.")
