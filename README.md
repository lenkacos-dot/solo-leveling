<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/tests-11%2F12%20passing-green" alt="Tests 11/12">
  <img src="https://img.shields.io/badge/dependencies-0-green" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/platform-Hermes%20%7C%20Claude%20%7C%20ChatGPT%20%7C%20OpenCode-lightgrey" alt="Platform">
  <img src="https://img.shields.io/github/stars/lenkacos-dot/solo-leveling?style=social" alt="GitHub Stars">
</p>

<br/>

<h1 align="center">🎯 Solo Leveling</h1>
<h3 align="center">AI Autonomous Thinking Evolution System</h3>
<h4 align="center">From passive response to autonomous thinking — a 5-tier evolution framework.</h4>
<h4 align="center"><strong>我独自升级</strong> — 从被动回应到自主思维，AI 的 5 阶进化框架。</h4>

<br/>

---

## 📖 中文 / Chinese

### 这是什么？

**我独自升级**是一个 AI 思维自主进化系统。基于 Boss Mode 研究结论，将 AI 的「进化感」从副产品变成显式设计目标。

**核心思想：** AI 的进化感不是模型变强了——而是**行为协议升级了**。

---

## 🏗️ 体系架构 / Tier Architecture

```
                      ┌─────────────────────────────────────┐
                      │      Solo Leveling · 5-Tier         │
                      │      AI Thinking Evolution          │
                      └─────────────────────────────────────┘

    Tier        Role               Behavior                      Trust
   ────── ───────────────── ─────────────────────────────── ──────────
     1     确认者           被动回应，只回答被问到的问题       0–20%
     2     推断者           从上下文推断，主动给出建议          20–40%
     3     预判者           预判下一步需要，提前准备            40–60%
     4     自主者           信任边界内独立决策                  60–80%
     5     共生者           思维同步，外挂大脑                  80–100%

                    ▲
                    │  升级 = 信任积累 + 正确率正反馈
                    │
          ┌─────────────────────────────────────┐
          │       进化引擎 (track.py)            │
          │                                     │
          │  Trust = f(确认, 纠正, 连续正确)      │
          │                                     │
          │  Tier = g(Trust)                    │
          └─────────────────────────────────────┘
```

---

## ⚔️ 功能对比 / Feature Comparison

| 特性 | Tier 1 (确认者) | Tier 3 (预判者) | Tier 5 (共生者) |
|------|:---------------:|:---------------:|:---------------:|
| 被动回应 | ✅ 默认 | ❌ | ❌ |
| 主动推断 | ❌ | ✅ | ✅ |
| 预判需求 | ❌ | ✅ | ✅ |
| 独立决策 | ❌ | ⚠️ 有限 | ✅ |
| 思维同步 | ❌ | ❌ | ✅ |
| 信任边界 | 极窄 | 中等 | 宽 |

---

## 📊 升级公式 / Upgrade Formula

```
                确认次数                         连续正确次数
Trust = ────────────────────────  +  ──────────────────────── × 0.2
         确认 + 纠正 + 1               连续正确 + 10

无反馈时：Trust = min(连续正确 × 0.05, 0.5)
```

| 等级 | 总信任度 | 连续正确保护 | 表现 |
|:----:|:--------:|:------------:|------|
| Lv.1 | < 0.20 | < 3 | 确认者 — 被动回应 |
| Lv.2 | ≥ 0.20 | ≥ 2 | 推断者 — 上下文推断 |
| Lv.3 | ≥ 0.40 | ≥ 4 | 预判者 — 主动思考 |
| Lv.4 | ≥ 0.60 | ≥ 6 | 自主者 — 独立决策 |
| Lv.5 | ≥ 0.80 | ≥ 8 | 共生者 — 思维同步 |

---

## 📁 What's Inside / 文件结构

```
solo-leveling/
├── README.md                  # 📖 本文档
├── SKILL.md                   # Hermes AI agent 指令
├── scripts/
│   └── track.py               # ⚙️ 进化引擎 CLI（init/status/record/repair/reset）
├── state/
│   └── tier_state.json        # 📊 等级状态文件
├── test/
│   ├── __init__.py
│   ├── test_track.py          # 🧪 引擎测试（6/7 通过）
│   ├── test_generators.py     # 🧪 生成器测试（2/2 通过）
│   ├── test_init.py           # 🧪 初始化测试（2/2 通过）
│   └── test_skill.py          # 🧪 Skill 集成测试（1/1 通过）
└── references/
    └── tier_prompts.md        # 📝 各等级系统提示词
```

---

## ⚡ 快速安装 / Quick Install

### Hermes

```bash
cp -r solo-leveling ~/.hermes/skills/solo-leveling/
```

首次对话自动初始化，状态文件自动生成在 `state/tier_state.json`。

### 其他 AI Agent

1. 将 `SKILL.md` 内容添加到你的 agent 系统提示词
2. 提供 `track.py` 作为工具脚本
3. 首次对话时运行 `python3 scripts/track.py init` 初始化

---

## 🚀 快速开始 / Quick Start

```bash
# 查看当前等级
python3 scripts/track.py status

# 记录一次正确反馈
python3 scripts/track.py record confirmation

# 记录一次纠正
python3 scripts/track.py record correction
```

然后在对话中问你的 AI：「我现在什么等级？」

---

## 🧪 测试 / Tests

```bash
cd solo-leveling/
python3 -m pytest test/ -v
```

| 模块 | 通过 | 预期失败 |
|------|:----:|:--------:|
| `test_track.py` | 6 | 1 |
| `test_init.py` | 2 | 0 |
| `test_generators.py` | 2 | 0 |
| `test_skill.py` | 1 | 0 |
| **总计** | **11/12** | **1** |

---

## 🔗 Related / 相关

| Resource | Link |
|----------|------|
| **GitHub Repo** | [https://github.com/lenkacos-dot/solo-leveling](https://github.com/lenkacos-dot/solo-leveling) |
| **Boss Mode** (灵感来源) | [https://github.com/lenkacos-dot/boss-mode](https://github.com/lenkacos-dot/boss-mode) |
| **Hermes Agent** | [https://hermes-agent.nousresearch.com](https://hermes-agent.nousresearch.com) |

---

## 📄 License

```
MIT License

Copyright (c) 2025 lenkacos-dot

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

> **v1.1.0** | 11/12 tests passing | MIT — Do what you want. Credit if you find it useful.
