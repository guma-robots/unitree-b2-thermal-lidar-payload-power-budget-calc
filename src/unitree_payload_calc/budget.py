"""Pure-Python Unitree B2/B2-W/Go2-W top-deck payload, CoG, 24V/48V aux & IP67/Ex check."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any, Dict, List, Optional


PLATFORM_SPECS: Dict[str, Dict[str, float]] = {
    "b2": {
        "max_continuous_kg": 40.0,
        "max_cog_offset_mm": 60.0,
        "max_aux_watts": 350.0,
        "battery_wh": 2250.0,
        "base_locomotion_watts": 420.0,
    },
    "b2_w": {
        "max_continuous_kg": 40.0,
        "max_cog_offset_mm": 60.0,
        "max_aux_watts": 350.0,
        "battery_wh": 2250.0,
        "base_locomotion_watts": 380.0,
    },
    "b2_ex": {
        "max_continuous_kg": 35.0,
        "max_cog_offset_mm": 55.0,
        "max_aux_watts": 300.0,
        "battery_wh": 2250.0,
        "base_locomotion_watts": 440.0,
    },
    "go2_w": {
        "max_continuous_kg": 8.0,
        "max_cog_offset_mm": 35.0,
        "max_aux_watts": 120.0,
        "battery_wh": 295.0,
        "base_locomotion_watts": 160.0,
    },
}

HAZARDOUS_ZONES = {"zone_1", "zone_2", "zone_21", "zone_22", "atex_ex"}
SAFE_ZONES = {"general_indoor", "general_outdoor", "substation_non_ex"}

DEFAULT_DEMO_STACK: Dict[str, Any] = {
    "stack_id": "b2_substation_thermal_mid360_demo",
    "platform": "b2",
    "zone_class": "substation_non_ex",
    "outdoor_weather_exposed": True,
    "battery_reserve_pct": 15.0,
    "dcdc_efficiency_pct": 88.0,
    "min_required_runtime_hours": 2.0,
    "payload_quote_mode": "custom_quote_only",
    "modules": [
        {
            "name": "dual_eo_ir_thermal_gimbal",
            "mass_kg": 4.2,
            "x_offset_mm": 120.0,
            "rail_voltage": 24,
            "watts": 38.0,
            "ip_rating": 66,
            "pricing_mode": "custom_quote_only",
            "unit_price_usd": None,
        },
        {
            "name": "livox_mid360_mast",
            "mass_kg": 0.9,
            "x_offset_mm": -80.0,
            "rail_voltage": 24,
            "watts": 9.5,
            "ip_rating": 67,
            "pricing_mode": "custom_quote_only",
            "unit_price_usd": None,
        },
        {
            "name": "industrial_5g_cpe_edge_box",
            "mass_kg": 2.1,
            "x_offset_mm": -140.0,
            "rail_voltage": 48,
            "watts": 28.0,
            "ip_rating": 65,
            "pricing_mode": "custom_quote_only",
            "unit_price_usd": None,
        },
    ],
}


@dataclass(frozen=True)
class PayloadFinding:
    """Single deterministic mechanical, power, IP67/Ex, or pricing finding."""

    code: str
    severity: str
    message: str
    remediation: str


@dataclass(frozen=True)
class PayloadBudgetReport:
    """Structured top-deck payload weight, CoG shift, rail watts & runtime report."""

    stack_id: str
    platform: str
    zone_class: str
    status: str
    total_payload_kg: float
    max_continuous_kg: float
    cog_offset_mm: float
    aux_24v_watts: float
    aux_48v_watts: float
    aux_dc_input_watts: float
    bare_runtime_hours: float
    loaded_runtime_hours: float
    runtime_reduction_pct: float
    custom_quote_only_modules: int
    user_quoted_payload_usd: float
    findings: List[PayloadFinding]

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["findings"] = [asdict(item) for item in self.findings]
        return payload


def _finite_num(value: Any, name: str, allow_zero: bool = True, allow_neg: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite (got {value!r})")
    if not allow_neg:
        if allow_zero and num < 0.0:
            raise ValueError(f"{name} must be >= 0")
        if not allow_zero and num <= 0.0:
            raise ValueError(f"{name} must be > 0")
    return num


def evaluate_payload_budget(manifest: Dict[str, Any]) -> PayloadBudgetReport:
    """Validate payload mass, CoG offset, 24V/48V power draw, runtime & IP67/Ex rules."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")

    stack_id = str(manifest.get("stack_id") or "unnamed_payload_stack").strip()
    platform = str(manifest.get("platform") or "").strip().lower()
    if platform not in PLATFORM_SPECS:
        raise ValueError(f"unsupported platform {platform!r}; expected {sorted(PLATFORM_SPECS)}")

    zone = str(manifest.get("zone_class") or "general_outdoor").strip().lower()
    if zone not in HAZARDOUS_ZONES and zone not in SAFE_ZONES:
        raise ValueError(f"unsupported zone_class {zone!r}")

    outdoor = bool(manifest.get("outdoor_weather_exposed", True))
    reserve_pct = _finite_num(manifest.get("battery_reserve_pct", 15.0), "battery_reserve_pct")
    if reserve_pct >= 90.0:
        raise ValueError("battery_reserve_pct must be < 90")
    eff_pct = _finite_num(manifest.get("dcdc_efficiency_pct", 88.0), "dcdc_efficiency_pct", allow_zero=False)
    if eff_pct > 100.0:
        raise ValueError("dcdc_efficiency_pct must be <= 100")
    min_runtime = _finite_num(manifest.get("min_required_runtime_hours", 1.5), "min_required_runtime_hours", allow_zero=False)

    modules_raw = manifest.get("modules")
    if not isinstance(modules_raw, list) or len(modules_raw) == 0:
        raise ValueError("modules must be a non-empty list")

    spec = PLATFORM_SPECS[platform]
    findings: List[PayloadFinding] = []

    if zone in HAZARDOUS_ZONES and platform != "b2_ex":
        findings.append(
            PayloadFinding(
                code="NON_EX_IP67_IN_HAZARDOUS_ZONE",
                severity="REJECT",
                message=(
                    f"Platform '{platform}' carries IP67 ingress protection only (NOT ATEX/IECEx) "
                    f"and is forbidden in hazardous zone '{zone}'."
                ),
                remediation="Use certified B2-Ex with Ex-rated sensor enclosures for Zone 1/2 deployments.",
            )
        )

    tot_mass = 0.0
    weighted_x = 0.0
    w24 = 0.0
    w48 = 0.0
    custom_quote_cnt = 0
    quoted_usd = 0.0

    for idx, mod in enumerate(modules_raw):
        if not isinstance(mod, dict):
            raise ValueError(f"modules[{idx}] must be an object")
        mname = str(mod.get("name") or f"module_{idx + 1}").strip()
        mass = _finite_num(mod.get("mass_kg"), f"modules[{idx}].mass_kg", allow_zero=False)
        x_mm = _finite_num(mod.get("x_offset_mm", 0.0), f"modules[{idx}].x_offset_mm", allow_neg=True)
        rail_v = int(_finite_num(mod.get("rail_voltage", 24), f"modules[{idx}].rail_voltage", allow_zero=False))
        if rail_v not in {24, 48}:
            raise ValueError(f"modules[{idx}].rail_voltage must be 24 or 48 (got {rail_v})")
        watts = _finite_num(mod.get("watts"), f"modules[{idx}].watts")
        ip_rat = int(_finite_num(mod.get("ip_rating", 65), f"modules[{idx}].ip_rating"))

        tot_mass += mass
        weighted_x += mass * x_mm
        if rail_v == 24:
            w24 += watts
        else:
            w48 += watts

        if outdoor and ip_rat < 65:
            findings.append(
                PayloadFinding(
                    code="OUTDOOR_PAYLOAD_IP_TOO_LOW",
                    severity="REJECT",
                    message=f"Module '{mname}' has IP{ip_rat} (< IP65) on an outdoor-exposed patrol stack.",
                    remediation="Upgrade enclosure to >= IP65/IP67 weatherproofing before outdoor rain/dust runs.",
                )
            )

        pmode = str(mod.get("pricing_mode") or "custom_quote_only").strip().lower()
        praw = mod.get("unit_price_usd")
        if pmode == "custom_quote_only" and praw is None:
            custom_quote_cnt += 1
        elif praw is not None:
            quoted_usd += _finite_num(praw, f"modules[{idx}].unit_price_usd", allow_zero=False)
        else:
            raise ValueError(f"modules[{idx}] pricing_mode='user_quote' requires unit_price_usd")

    cog_mm = abs(weighted_x / tot_mass) if tot_mass > 0 else 0.0
    max_kg = spec["max_continuous_kg"]
    max_cog = spec["max_cog_offset_mm"]
    max_aux = spec["max_aux_watts"]

    if tot_mass > max_kg:
        findings.append(
            PayloadFinding(
                code="PAYLOAD_EXCEEDS_CONTINUOUS_CAP",
                severity="REJECT",
                message=f"Top-deck mass {tot_mass:.2f} kg exceeds {platform} continuous cap {max_kg:.1f} kg.",
                remediation="Trim payload mass or upgrade from Go2-W to B2/B2-W chassis.",
            )
        )
    elif tot_mass > max_kg * 0.85:
        findings.append(
            PayloadFinding(
                code="PAYLOAD_NEAR_CONTINUOUS_CAP",
                severity="WARN",
                message=f"Top-deck mass uses {tot_mass / max_kg * 100:.1f}% of {platform} continuous rating.",
                remediation="Verify joint temperature margins on slopes or prolonged climbs.",
            )
        )

    if cog_mm > max_cog:
        findings.append(
            PayloadFinding(
                code="COG_OFFSET_OUT_OF_ENVELOPE",
                severity="REJECT",
                message=f"Longitudinal payload CoG shift {cog_mm:.1f} mm exceeds +/-{max_cog:.1f} mm limit.",
                remediation="Shift heavy battery/CPE/gimbal mounts closer to chassis center of mass.",
            )
        )

    aux_load_watts = w24 + w48
    aux_input_watts = aux_load_watts / (eff_pct / 100.0)
    if aux_input_watts > max_aux:
        findings.append(
            PayloadFinding(
                code="AUX_POWER_RAIL_OVERLOAD",
                severity="REJECT",
                message=f"DC-DC input auxiliary draw {aux_input_watts:.1f} W exceeds {platform} rail cap {max_aux:.1f} W.",
                remediation="Reduce peak gimbal/compute draw or add an isolated payload battery pack.",
            )
        )

    usable_wh = spec["battery_wh"] * (1.0 - reserve_pct / 100.0)
    base_w = spec["base_locomotion_watts"]
    payload_penalty = 1.0 + 0.30 * (tot_mass / max_kg)
    loaded_total_w = base_w * payload_penalty + aux_input_watts

    bare_hr = usable_wh / base_w
    loaded_hr = usable_wh / loaded_total_w
    reduction_pct = (1.0 - loaded_hr / bare_hr) * 100.0

    if loaded_hr < min_runtime:
        findings.append(
            PayloadFinding(
                code="LOADED_RUNTIME_BELOW_TARGET",
                severity="REJECT",
                message=f"Loaded patrol runtime {loaded_hr:.2f} h is below target {min_runtime:.2f} h.",
                remediation="Lower auxiliary draw, shorten patrol segment, or budget a hot-swap spare pack.",
            )
        )

    if custom_quote_cnt > 0:
        findings.append(
            PayloadFinding(
                code="CUSTOM_QUOTE_PAYLOAD_MODULES",
                severity="WARN",
                message=f"{custom_quote_cnt} payload module(s) use 'custom_quote_only' (no fabricated MSRP).",
                remediation="Request formal turnkey integration quote via lllrobots.com or robotandpet.com.",
            )
        )

    severities = {item.severity for item in findings}
    if "REJECT" in severities:
        status = "REJECT"
    elif "WARN" in severities:
        status = "WARN"
    else:
        status = "PASS"

    return PayloadBudgetReport(
        stack_id=stack_id,
        platform=platform,
        zone_class=zone,
        status=status,
        total_payload_kg=round(tot_mass, 2),
        max_continuous_kg=max_kg,
        cog_offset_mm=round(cog_mm, 1),
        aux_24v_watts=round(w24, 1),
        aux_48v_watts=round(w48, 1),
        aux_dc_input_watts=round(aux_input_watts, 1),
        bare_runtime_hours=round(bare_hr, 2),
        loaded_runtime_hours=round(loaded_hr, 2),
        runtime_reduction_pct=round(reduction_pct, 1),
        custom_quote_only_modules=custom_quote_cnt,
        user_quoted_payload_usd=round(quoted_usd, 2),
        findings=findings,
    )
