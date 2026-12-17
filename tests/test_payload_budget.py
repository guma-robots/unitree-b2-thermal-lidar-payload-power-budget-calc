import copy
import json
from pathlib import Path
import tempfile
import unittest

from unitree_payload_calc import DEFAULT_DEMO_STACK, evaluate_payload_budget
from unitree_payload_calc.cli import main as cli_main


class TestPayloadBudgetCalc(unittest.TestCase):
    def test_01_demo_b2_thermal_mid360_warns_only_for_custom_quote(self) -> None:
        report = evaluate_payload_budget(copy.deepcopy(DEFAULT_DEMO_STACK))
        self.assertEqual(report.status, "WARN")
        self.assertEqual(report.custom_quote_only_modules, 3)
        self.assertGreater(report.loaded_runtime_hours, 2.0)
        self.assertEqual([f.code for f in report.findings], ["CUSTOM_QUOTE_PAYLOAD_MODULES"])

    def test_02_user_quoted_b2_w_substation_passes_clean(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["platform"] = "b2_w"
        for m in cfg["modules"]:
            m["pricing_mode"] = "user_quote"
            m["unit_price_usd"] = 1000.0
        report = evaluate_payload_budget(cfg)
        self.assertEqual(report.status, "PASS")
        self.assertEqual(report.findings, [])
        self.assertEqual(report.user_quoted_payload_usd, 3000.0)

    def test_03_standard_b2_ip67_blocked_in_atex_hazardous_zone(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["zone_class"] = "zone_1"
        r1 = evaluate_payload_budget(cfg)
        self.assertEqual(r1.status, "REJECT")
        self.assertIn("NON_EX_IP67_IN_HAZARDOUS_ZONE", {f.code for f in r1.findings})

        cfg["platform"] = "b2_ex"
        r2 = evaluate_payload_budget(cfg)
        self.assertNotIn("NON_EX_IP67_IN_HAZARDOUS_ZONE", {f.code for f in r2.findings})

    def test_04_go2_w_payload_overload_and_near_cap(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["platform"] = "go2_w"
        cfg["min_required_runtime_hours"] = 0.8
        cfg["modules"] = [
            {"name": "heavy_gimbal", "mass_kg": 9.5, "x_offset_mm": 0.0, "rail_voltage": 24, "watts": 30.0, "ip_rating": 66}
        ]
        r1 = evaluate_payload_budget(cfg)
        self.assertEqual(r1.status, "REJECT")
        self.assertIn("PAYLOAD_EXCEEDS_CONTINUOUS_CAP", {f.code for f in r1.findings})

        cfg["modules"][0]["mass_kg"] = 7.2
        r2 = evaluate_payload_budget(cfg)
        self.assertIn("PAYLOAD_NEAR_CONTINUOUS_CAP", {f.code for f in r2.findings})

    def test_05_cog_offset_out_of_envelope_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["modules"] = [
            {"name": "front_mast", "mass_kg": 6.0, "x_offset_mm": 110.0, "rail_voltage": 24, "watts": 20.0, "ip_rating": 66}
        ]
        report = evaluate_payload_budget(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("COG_OFFSET_OUT_OF_ENVELOPE", {f.code for f in report.findings})

    def test_06_aux_power_rail_overload_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["modules"][2]["watts"] = 320.0
        report = evaluate_payload_budget(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("AUX_POWER_RAIL_OVERLOAD", {f.code for f in report.findings})

    def test_07_low_ip_rating_outdoor_module_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["modules"][0]["ip_rating"] = 54
        report = evaluate_payload_budget(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("OUTDOOR_PAYLOAD_IP_TOO_LOW", {f.code for f in report.findings})

    def test_08_runtime_below_target_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["min_required_runtime_hours"] = 5.0
        report = evaluate_payload_budget(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("LOADED_RUNTIME_BELOW_TARGET", {f.code for f in report.findings})

    def test_09_runtime_derating_percentage_increases_with_payload(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        r1 = evaluate_payload_budget(cfg)
        cfg["modules"][0]["mass_kg"] = 20.0
        cfg["modules"][0]["x_offset_mm"] = 0.0
        r2 = evaluate_payload_budget(cfg)
        self.assertLess(r2.loaded_runtime_hours, r1.loaded_runtime_hours)
        self.assertGreater(r2.runtime_reduction_pct, r1.runtime_reduction_pct)

    def test_10_custom_quote_only_never_invents_prices(self) -> None:
        report = evaluate_payload_budget(copy.deepcopy(DEFAULT_DEMO_STACK))
        self.assertEqual(report.user_quoted_payload_usd, 0.0)
        self.assertEqual(report.custom_quote_only_modules, 3)

    def test_11_nan_mass_or_bad_voltage_fails_closed(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["modules"][0]["mass_kg"] = float("nan")
        with self.assertRaises(ValueError):
            evaluate_payload_budget(cfg)

        cfg2 = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg2["modules"][0]["rail_voltage"] = 12
        with self.assertRaises(ValueError):
            evaluate_payload_budget(cfg2)

    def test_12_cli_demo_audit_strict_and_json(self) -> None:
        self.assertEqual(cli_main(["demo", "--json"]), 0)
        self.assertEqual(cli_main(["demo", "--strict"]), 1)
        cfg = copy.deepcopy(DEFAULT_DEMO_STACK)
        cfg["zone_class"] = "zone_2"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ex_reject.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            self.assertEqual(cli_main(["audit", str(p)]), 1)


if __name__ == "__main__":
    unittest.main()
