# Unitree B2 / B2-W / Go2-W Payload & Power Budget Rules (EN / 中文)

Rules implemented in `unitree_payload_calc.budget.evaluate_payload_budget`:

1. **IP67 vs Certified B2-Ex Hazardous Zone Gate**
   - `zone_class` in `{"zone_1", "zone_2", "zone_21", "zone_22", "atex_ex"}` requires `platform == "b2_ex"`. Standard `b2`, `b2_w`, and `go2_w` are `IP67` only (`NON_EX_IP67_IN_HAZARDOUS_ZONE`, `REJECT`).

2. **Mass & Longitudinal CoG Envelope**
   - Continuous payload caps: `40.0 kg` (`b2`/`b2_w`), `35.0 kg` (`b2_ex`), `8.0 kg` (`go2_w`).
   - Longitudinal CoG offset `abs(sum(mass_i * x_mm_i) / sum(mass_i))` must stay within `+/-60.0 mm` (`b2`/`b2_w`), `+/-55.0 mm` (`b2_ex`), or `+/-35.0 mm` (`go2_w`).

3. **24V / 48V Aux Rail, DC-DC Efficiency & Runtime Derating**
   - Sums `24V` and `48V` module watts and divides by `dcdc_efficiency_pct / 100`.
   - Exceeding `max_aux_watts` (`350 W` B2/B2-W, `300 W` B2-Ex, `120 W` Go2-W) raises `AUX_POWER_RAIL_OVERLOAD` (`REJECT`).
   - `loaded_runtime_hours = usable_wh / (base_locomotion_watts * (1 + 0.30 * mass_ratio) + aux_input_watts)`.

4. **Outdoor IP Floor & Custom Quotes**
   - Outdoor stacks reject any module with `ip_rating < 65`.
   - `pricing_mode="custom_quote_only"` with `unit_price_usd=null` never invents vendor MSRP numbers.
