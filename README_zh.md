# unitree-b2-thermal-lidar-payload-power-budget-calc

**零依赖 Python 3.9+ 宇树 `B2 / B2-W / Go2-W` 巡检集成商顶载重量、纵向重心（CoG）偏移、`24V / 48V` 辅电功耗预算、续航折减以及标准 `IP67` 与认证 `B2-Ex` 防爆准入核验 CLI。**

[English README](README.md) · [中英对照载荷规范](https://guma-robots.github.io/unitree-b2-thermal-lidar-payload-power-budget-calc/) · [GitHub Pages 文档](docs/PAYLOAD_BUDGET_GATES_ZH_EN.md) · [鼓马机器人官网](https://www.lllrobots.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) · [机复宝二手 48 项巡检机](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc)

---

## 不虚构载荷目录价原则

本工具不在代码里硬编码任何双光云台、雷达或工业路由器价格。模块默认保留 `custom_quote_only`（`unit_price_usd: null`），仅在用户显式提供采购单价（`user_quote`）时才汇总载荷金额。

---

## 核心机械、供电与防爆门禁

1. **标准 `IP67` 与 `B2-Ex` 防爆严格隔离**：油气/化工防爆区（`zone_1 / zone_2 / zone_21 / zone_22 / atex_ex`）若误配标准 `B2 / B2-W / Go2-W`（仅 `IP67` 防护，非防爆），直接 `REJECT` 并提示须选用认证 `B2-Ex`。
2. **持续载重与重心偏移校验**：校验 `B2/B2-W (40 kg)`、`B2-Ex (35 kg)`、`Go2-W (8 kg)` 顶载上限与加权纵向重心偏移量，防止爬坡或越障姿态失稳。
3. **`24V / 48V` 辅电与真实续航折减**：按 DC-DC 转换效率折算辅电母线总输入功耗，并叠加负载行走功耗惩罚，实算空载 vs 满载巡检续航与百分比折减。
4. **户外防护底线**：户外场景下任一载荷低于 `IP65` 直接拦截拒收。

---

## 快速使用

```bash
git clone https://github.com/guma-robots/unitree-b2-thermal-lidar-payload-power-budget-calc.git
cd unitree-b2-thermal-lidar-payload-power-budget-calc

# 运行内置 B2 变电站双光热成像+Mid-360+5G CPE 演示
PYTHONPATH=src python3 -m unitree_payload_calc.cli demo

# 核验通过样例与 Go2-W 超载/防爆拒收样例
PYTHONPATH=src python3 -m unitree_payload_calc.cli audit examples/b2_thermal_mid360_cpe_pass.json --json
PYTHONPATH=src python3 -m unitree_payload_calc.cli audit examples/go2w_overload_ex_zone_reject.json

# 运行 12 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 工业巡检载荷集成与 48 项二手主机

- **鼓马机器人（GUMA Robots）B2 / B2-Ex 载荷集成与供电线束支持**：[Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc)
- **机复宝（JiFuBao）48 项验机二手工业巡检整机**：[robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-b2-thermal-lidar-payload-power-budget-calc)
- **联系渠道**：`hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

开源协议：`MIT`
