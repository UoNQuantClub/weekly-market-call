"""Factor calculation helper for UoN Quant Club Weekly Market Call.

Usage:
    Import get_combined_factors() and pass it a SQLite database path and the
    member IDs to exclude. This module does not generate round reports.
"""
import sqlite3


def get_combined_factors(db_path: str, remove_ids: tuple) -> dict:
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        ph = ",".join("?" for _ in remove_ids)
        exclusion = f"AND m.member_id NOT IN ({ph})" if remove_ids else ""

        def _fetch(is_bc: bool) -> dict:
            cond = (
                "f.event_type LIKE 'BOOTCAMP%'"
                if is_bc
                else "f.event_type NOT LIKE 'BOOTCAMP%'"
            )
            rows = cur.execute(
                f"""
                SELECT m.member_id, COALESCE(SUM(f.points), 0.0)
                FROM members m
                LEFT JOIN factor_events f ON m.member_id = f.member_id AND {cond}
                WHERE m.member_id >= 'UON-QFC-2026-003' {exclusion}
                GROUP BY m.member_id
                """,
                remove_ids,
            ).fetchall()
            if not rows:
                return {}
            mn, mx = min(row[1] for row in rows), max(row[1] for row in rows)
            denom = mx - mn if mx > mn else 1.0
            return {row[0]: (row[1] - mn) / denom for row in rows}

        fa, fb = _fetch(False), _fetch(True)
        return {
            member_id: 0.5 * (fa.get(member_id, 0.0) + fb.get(member_id, 0.0))
            for member_id in set(fa) | set(fb)
        }
    finally:
        conn.close()
