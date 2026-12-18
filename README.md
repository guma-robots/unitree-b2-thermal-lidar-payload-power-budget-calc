# unitree-b2-thermal-lidar-payload-power-budget-calc

<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**B2 Substation & Security Patrol Dev (IP67; Ex zones require B2-Ex)**](https://www.lllrobots.com/solutions/power-grid-substation-inspection.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc)
<!-- JIFUBAO_TOP_DESK:END -->

**Zero-dependency Python 3.9+ top-deck payload weight, longitudinal center-of-gravity (`CoG`) shift, `24V / 48V` auxiliary rail power budget, runtime derating, and `IP67` vs certified `B2-Ex` hazardous-zone validator for Unitree `B2`, `B2-W`, `B2-Ex`, and `Go2-W` patrol integrators.**

[中文说明 (README_zh.md)](README_zh.md) · [Bilingual Payload Rules](https://guma-robots.github.io/unitree-b2-thermal-lidar-payload-power-budget-calc/) · [GitHub Pages Guide](docs/PAYLOAD_BUDGET_GATES_ZH_EN.md) · [GUMA Robots](https://www.lllrobots.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) · [JiFuBao Pre-Owned Patrol Fleet](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc)

---


<!-- R48_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_sgcc_substation_field.webp" alt="Unitree B2 substation field payload patrol 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_substation_sim_patrol.webp" alt="Unitree B2 patrol route simulation 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-b2-thermal-lidar-payload-power-budget-calc.git && cd unitree-b2-thermal-lidar-payload-power-budget-calc && PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R48_2026_VISUAL_HERO:END -->
## No Fabricated Payload Pricing

This CLI embeds zero hardcoded sensor or gimbal MSRP tables. Every mounted module defaults to `pricing_mode: "custom_quote_only"` (`unit_price_usd: null`) until your integration engineer supplies exact RFQ prices under `user_quote`.

---

## Evaluated Mechanical, Power & Compliance Gates

| Gate | Checked Envelope | Outcome |
|---|---|---|
| `IP67` vs `B2-Ex` Zone | `zone_1`, `zone_2`, `zone_21`, `zone_22`, `atex_ex` vs `b2` / `b2_w` / `go2_w` | Standard `IP67` platforms -> `REJECT`; requires certified `B2-Ex` |
| Payload & CoG Offset | `<= 40 kg` (`B2/B2-W`), `<= 35 kg` (`B2-Ex`), `<= 8 kg` (`Go2-W`), CoG shift `<= +/-35..60 mm` | Exceeding continuous cap or CoG limit -> `REJECT`; `> 85%` mass -> `WARN` |
| `24V / 48V` Aux & Runtime | DC-DC input draw vs `max_aux_watts` & `loaded_runtime_hours >= target` | Rail overload, outdoor `< IP65` sensor, or under-target runtime -> `REJECT` |

---

## Quick Start

```bash
git clone https://github.com/guma-robots/unitree-b2-thermal-lidar-payload-power-budget-calc.git
cd unitree-b2-thermal-lidar-payload-power-budget-calc

# Run bundled B2 substation demo (dual EO/IR thermal gimbal + Livox Mid-360 + 5G CPE)
PYTHONPATH=src python3 -m unitree_payload_calc.cli demo

# Audit passing B2-W substation stack & rejecting overloaded/Ex-zone Go2-W stack
PYTHONPATH=src python3 -m unitree_payload_calc.cli audit examples/b2_thermal_mid360_cpe_pass.json --json
PYTHONPATH=src python3 -m unitree_payload_calc.cli audit examples/go2w_overload_ex_zone_reject.json

# Run 12 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Turnkey Patrol Payloads & 48-Point Pre-Owned Units

- **B2 / B2-W / B2-Ex Integration & Power Harness (GUMA Robots)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc)
- **48-Point Inspected Pre-Owned Patrol Chassis (JiFuBao)**: [robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc)
- **Contact**: `hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

License: `MIT`
