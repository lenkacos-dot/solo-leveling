# 🎯 Solo Leveling — AI Autonomous Thinking Evolution System

> **From passive response to autonomous thinking — a 5-tier evolution framework.**

[English below / 中文在上]

---

## 中文 / Chinese

**我独自升级** 是一个 AI 思维自主进化系统。

基于 Boss Mode 研究结论，将 AI 的「进化感」从副产品变成显式设计目标。

### 核心思想

AI 的进化感不是模型变强了——而是**行为协议升级了**。

```
Tier 1 ─── 确认者（默认模式 - 被动回应）
Tier 2 ─── 推断者（Boss Mode - 从上下文推断）
Tier 3 ─── 预判者（主动思考 - 准备下一步）
Tier 4 ─── 自主者（独立决策 - 信任边界内自主）
Tier 5 ─── 共生者（思维同步 - 外挂大脑）
```

### 安装

本 skill 可安装到任意 AI agent 的 skills 目录。以 Hermes 为例：

```bash
cp -r solo-leveling-share ~/.hermes/skills/solo-leveling/
```

首次对话自动初始化。状态文件自动生成在 `state/tier_state.json`。

### 快速启动

```bash
# 查看状态
python3 scripts/track.py status
```

然后在对话中问你的 AI：「我现在什么等级？」

---

## English

**Solo Leveling** is an AI thinking evolution system.

Based on Boss Mode research, it turns the "evolution feeling" from a side effect into an explicit design goal.

### Core Concept

An AI's perceived evolution isn't about getting smarter — it's about **behavioral protocol upgrades**.

```
Tier 1 ─── Confirmers (default mode - passive response)
Tier 2 ─── Inferrers (Boss Mode - context-based inference)
Tier 3 ─── Predictors (proactive thinking - prepare next steps)
Tier 4 ─── Autonomists (independent decisions - within trust boundary)
Tier 5 ─── Symbionts (cognitive syncing - external brain)
```

### Installation

Install into any AI agent's skills directory. Example for Hermes:

```bash
cp -r solo-leveling-share ~/.hermes/skills/solo-leveling/
```

Auto-initializes on first contact. State file created in `state/tier_state.json`.

### Quick Start

```bash
# Check status
python3 scripts/track.py status
```

Then ask your AI: "What level am I?"

---

## Five Tiers

| Tier | Name | When Uncertain | Error Cost |
|------|------|---------------|------------|
| Lv.1 | Confirmer 💭 | Ask for clarification | Waiting = correct |
| Lv.2 | Inferrer 🧩 | Infer from context | Wrong inference = learning signal |
| Lv.3 | Predictor 🚀 | Prepare 2-3 possibilities | Wrong prediction → narrow scope |
| Lv.4 | Autonomist 🧠 | Decide within trust boundary | Independent decision radius by trust |
| Lv.5 | Symbiont 🤝 | Complete user's half-sentence | Error ≈ no correction needed |

## Upgrade Formula

```
trust_score = (confirmations * 1.0 + consecutive_correct * 1.5)
              / (confirmations + corrections + 1)

Tier 1 → 2: 10+ interactions, trust ≥ 0.6
Tier 2 → 3: 5+ consecutive correct, trust ≥ 0.75, corrections ≤ confirmations/3
Tier 3 → 4: 10+ consecutive correct, trust ≥ 0.85, corrections ≤ confirmations/5
Tier 4 → 5: 20+ consecutive correct, trust ≥ 0.92, corrections ≤ confirmations/6
```

## License

MIT — Do what you want. Credit the research if you find it useful.

## Links

- [Boss Mode](https://github.com/lenkacos-dot/boss-mode) — The research foundation
- [Ponytail Decision Ladder](https://github.com/DietrichGebert/ponytail) — Complementary concept