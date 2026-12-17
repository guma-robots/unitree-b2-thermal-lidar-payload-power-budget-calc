"""CLI entrypoint for unitree-b2-thermal-lidar-payload-power-budget-calc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .budget import DEFAULT_DEMO_STACK, PayloadBudgetReport, evaluate_payload_budget


def _format_report(report: PayloadBudgetReport) -> str:
    lines = [
        f"Unitree B2/Go2-W Payload & Power Budget [{report.status}]",
        f"  Stack / Chassis  : {report.stack_id} | {report.platform.upper()} | zone={report.zone_class}",
        (
            f"  Mass & Balance   : payload={report.total_payload_kg:.2f} / {report.max_continuous_kg:.1f} kg"
            f" | CoG_shift={report.cog_offset_mm:.1f} mm"
        ),
        (
            f"  Aux Rails & Time : 24V={report.aux_24v_watts:.1f}W + 48V={report.aux_48v_watts:.1f}W"
            f" (DC_in={report.aux_dc_input_watts:.1f}W) | runtime={report.loaded_runtime_hours:.2f}h"
            f" (vs {report.bare_runtime_hours:.2f}h bare, -{report.runtime_reduction_pct:.1f}%)"
        ),
    ]
    if not report.findings:
        lines.append("  Checks           : ALL PAYLOAD & POWER GATES PASSED (0 warnings, 0 blockers)")
    else:
        for item in report.findings:
            lines.append(f"  [{item.severity:6s}] {item.code}: {item.message}")
            lines.append(f"           Fix: {item.remediation}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-payload-calc",
        description="Zero-dependency Unitree B2/B2-W/Go2-W payload weight, CoG & 24V/48V power calculator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd_name in ("demo", "audit"):
        cmd = sub.add_parser(cmd_name)
        if cmd_name == "audit":
            cmd.add_argument("manifest", type=Path, help="Path to JSON payload stack manifest")
        cmd.add_argument("--json", action="store_true", help="Emit structured JSON report")
        cmd.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = dict(DEFAULT_DEMO_STACK) if args.command == "demo" else json.loads(args.manifest.read_text(encoding="utf-8"))
        report = evaluate_payload_budget(payload)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(_format_report(report))

    if report.status == "REJECT":
        return 1
    if args.strict and report.status == "WARN":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
