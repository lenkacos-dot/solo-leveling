#!/usr/bin/env python3
"""
Solo Leveling — AI Tier State Management Engine
================================================
Core engine for tracking AI thinking evolution state.
Manages tier transitions, trust scoring, and statistics.

Usage:
  python3 track.py status                  # Show current tier & stats
  python3 track.py upgrade                 # Force upgrade check
  python3 track.py record inference        # Record an inference event
  python3 track.py record correct          # Record correct inference
  python3 track.py record correction       # Record correction by user
  python3 track.py record confirmation     # Record confirmation by user
  python3 track.py prompt <1-5>            # Output tier thinking framework
  python3 track.py reset                   # Reset to Tier 1
"""

import json
import os
import sys
import datetime

# ── Constants ─────────────────────────────────────────────

# State lives in <skill_root>/state/ — portable across agents
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
STATE_DIR = os.path.join(SKILL_DIR, "state")
STATE_FILE = os.path.join(STATE_DIR, "tier_state.json")

TIER_NAMES = {
    1: "确认者 💭",
    2: "推断者 🧩",
    3: "预判者 🚀",
    4: "自主者 🧠",
    5: "共生者 🤝",
}

TIER_THRESHOLDS = {
    1: {"interactions": 0, "trust": 0.0, "consecutive_correct": 0, "max_correction_ratio": 1.0},
    2: {"interactions": 10, "trust": 0.6, "consecutive_correct": 0, "max_correction_ratio": 1.0},
    3: {"interactions": 0, "trust": 0.75, "consecutive_correct": 5, "max_correction_ratio": 1/3},
    4: {"interactions": 0, "trust": 0.85, "consecutive_correct": 10, "max_correction_ratio": 1/5},
    5: {"interactions": 0, "trust": 0.92, "consecutive_correct": 20, "max_correction_ratio": 1/6},
}

# ── Default State ─────────────────────────────────────────

DEFAULT_STATE = {
    "version": "1.0.0",
    "current_tier": 1,
    "created_at": "",
    "updated_at": "",
    "stats": {
        "total_interactions": 0,
        "inferences": 0,
        "correct_inferences": 0,
        "corrections": 0,
        "confirmations": 0,
        "consecutive_correct": 0,
        "trust_score": 0.0,
    },
    "history": {
        "upgrades": [],
        "downgrades": [],
        "correction_patterns": [],
        "user_model": {},
    },
}


# ── Core Functions ────────────────────────────────────────


def load_state():
    """Load state from file, or create default if not exists."""
    if not os.path.exists(STATE_FILE):
        state = dict(DEFAULT_STATE)
        state["created_at"] = datetime.datetime.now().isoformat()
        state["updated_at"] = datetime.datetime.now().isoformat()
        return state

    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    """Save state to file, creating directory if needed."""
    os.makedirs(STATE_DIR, exist_ok=True)
    state["updated_at"] = datetime.datetime.now().isoformat()
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def calculate_trust_score(state):
    """Calculate trust score from stats — gradual, no spikes.

    Two-path formula:

    Path 1 (has user feedback):
      base = confirmations / (confirmations + corrections + 1)
      bonus = (consecutive_correct / (consecutive_correct + 10)) * 0.2
      trust = base + bonus

    Path 2 (no user feedback yet — pure momentum):
      trust = min(consecutive_correct * 0.05, 0.5)
      Capped at 0.5 so pure momentum alone can't reach Lv.2 (needs 0.6).

    This prevents trust from spiking to 1.0 on a few correct events
    while still rewarding consistent streaks with a momentum bonus.
    """
    stats = state["stats"]
    c = stats["confirmations"]
    cr = stats["corrections"]
    cc = stats["consecutive_correct"]

    if c + cr > 0:
        # Path 1: real user feedback exists
        base = c / (c + cr + 1)
        bonus = (cc / (cc + 10)) * 0.2
        score = base + bonus
    else:
        # Path 2: only consecutive correct streak, no feedback yet
        score = min(cc * 0.05, 0.5)

    return round(min(1.0, max(0.0, score)), 4)


def check_upgrade(state):
    """Check if upgrade conditions are met for current tier → next tier."""
    current = state["current_tier"]
    if current >= 5:
        return False, "Already at max tier"

    next_tier = current + 1
    threshold = TIER_THRESHOLDS[next_tier]
    stats = state["stats"]

    conditions = []

    # Interaction check (only for Tier 1→2)
    if next_tier == 2:
        ok = stats["total_interactions"] >= threshold["interactions"]
        conditions.append(("interactions ≥ 10", stats["total_interactions"], threshold["interactions"], ok))
    else:
        conditions.append(("interactions", "N/A", "N/A", True))

    # Trust check
    trust_ok = state["stats"]["trust_score"] >= threshold["trust"]
    conditions.append(
        ("trust_score ≥ {:.2f}".format(threshold["trust"]),
         state["stats"]["trust_score"], threshold["trust"], trust_ok)
    )

    # Consecutive correct check
    consec_ok = stats["consecutive_correct"] >= threshold["consecutive_correct"]
    conditions.append(
        ("consecutive_correct ≥ {}".format(threshold["consecutive_correct"]),
         stats["consecutive_correct"], threshold["consecutive_correct"], consec_ok)
    )

    # Correction ratio (for Tier 2+)
    if next_tier >= 3:
        max_correction_ratio = threshold["max_correction_ratio"]
        actual_ratio = stats["corrections"] / max(1, stats["confirmations"])
        ratio_ok = actual_ratio <= max_correction_ratio
        conditions.append(
            ("corrections/confirmations ≤ {:.2f}".format(max_correction_ratio),
             actual_ratio, max_correction_ratio, ratio_ok)
        )
    else:
        conditions.append(("correction_ratio", "N/A", "N/A", True))

    all_ok = all(c[3] for c in conditions)
    return all_ok, conditions


def perform_upgrade(state):
    """Perform the upgrade to next tier."""
    old_tier = state["current_tier"]
    new_tier = old_tier + 1

    state["current_tier"] = new_tier
    state["history"]["upgrades"].append({
        "from": old_tier,
        "to": new_tier,
        "at": datetime.datetime.now().isoformat(),
        "stats_snapshot": dict(state["stats"]),
    })

    return old_tier, new_tier


def check_downgrade(state):
    """Check if downgrade is needed due to trust erosion."""
    current = state["current_tier"]
    if current <= 1:
        return False, None

    threshold = TIER_THRESHOLDS[current]
    stats = state["stats"]

    # Downgrade if trust_score drops 0.1 below current tier threshold
    if stats["trust_score"] < threshold["trust"] - 0.1:
        return True, "trust_score dropped below threshold - 0.1"

    # Downgrade if overall correction rate > 50% and enough interactions
    overall_correction_rate = stats["corrections"] / max(1, stats["corrections"] + stats["confirmations"])
    if overall_correction_rate > 0.5 and stats["total_interactions"] >= 5:
        return True, "overall correction rate > 50%"

    return False, None


def perform_downgrade(state, reason):
    """Perform downgrade to previous tier."""
    old_tier = state["current_tier"]
    new_tier = old_tier - 1

    state["current_tier"] = new_tier
    state["history"]["downgrades"].append({
        "from": old_tier,
        "to": new_tier,
        "reason": reason,
        "at": datetime.datetime.now().isoformat(),
        "stats_snapshot": dict(state["stats"]),
    })

    return old_tier, new_tier


# ── CLI Commands ──────────────────────────────────────────


def cmd_status():
    """Display current tier and stats."""
    state = load_state()
    t = state["current_tier"]
    s = state["stats"]

    print("🎯 我独自升级 — 状态报告")
    print("━" * 40)
    print(f"当前等级：Lv.{t} {TIER_NAMES.get(t, '未知')}")
    print(f"信任积分：{s['trust_score']:.2f}/1.00")
    print(f"连续正确：{s['consecutive_correct']} 次")
    print(f"总推断数：{s['inferences']} 次")
    print(f"正确推断：{s['correct_inferences']} 次")
    print(f"纠正次数：{s['corrections']} 次")
    print(f"确认次数：{s['confirmations']} 次")
    print(f"交互总数：{s['total_interactions']} 次")
    print()

    if t < 5:
        ok, conditions = check_upgrade(state)
        print("📊 升级条件检查 (→ Lv.{})：".format(t + 1))
        for label, current_val, needed, passed in conditions:
            marker = "✅" if passed else "❌"
            print(f"  {marker} {label} (当前: {current_val}, 需要: {needed})")
    else:
        print("🏆 已达最高等级 — 持续进化中")

    if state["history"]["upgrades"]:
        print()
        print("📈 进化历史：")
        for ev in state["history"]["upgrades"]:
            print(
                f"  Lv.{ev['from']} → Lv.{ev['to']} ({ev['at'][:19]})")

    if state["history"]["downgrades"]:
        print()
        print("📉 降级历史：")
        for ev in state["history"]["downgrades"]:
            print(
                f"  Lv.{ev['from']} → Lv.{ev['to']}: {ev['reason']} ({ev['at'][:19]})")


def cmd_upgrade():
    """Check and perform upgrade if conditions met."""
    state = load_state()

    if state["current_tier"] >= 5:
        print("🏆 已达最高等级（Lv.5 共生者），无需升级")
        return

    ok, conditions = check_upgrade(state)
    if ok:
        old, new = perform_upgrade(state)
        save_state(state)
        print(f"🔥 我独自升级！")
        print(f"  Lv.{old} {TIER_NAMES[old]} → Lv.{new} {TIER_NAMES[new]}")
        print(f"  {TIER_NAMES[new]} — 思维模式已升级")

        # Print new tier's thinking framework
        print()
        print(get_tier_prompt(new))
    else:
        print("⏳ 升级条件尚未满足：")
        for label, current_val, needed, passed in conditions:
            marker = "✅" if passed else "❌"
            print(f"  {marker} {label} (当前: {current_val}, 需要: {needed})")


def cmd_record(event_type):
    """Record an event and recalculate trust score."""
    state = load_state()

    if event_type == "inference":
        state["stats"]["inferences"] += 1
        state["stats"]["total_interactions"] += 1
        print("📝 记录：推断事件 +1")

    elif event_type == "correct":
        state["stats"]["correct_inferences"] += 1
        state["stats"]["consecutive_correct"] += 1
        state["stats"]["total_interactions"] += 1
        print("✅ 记录：正确推断 +1")

    elif event_type == "correction":
        state["stats"]["corrections"] += 1
        state["stats"]["consecutive_correct"] = 0
        state["stats"]["total_interactions"] += 1
        print("🔧 记录：纠正 +1")

    elif event_type == "confirmation":
        state["stats"]["confirmations"] += 1
        state["stats"]["consecutive_correct"] += 1
        state["stats"]["total_interactions"] += 1
        print("👍 记录：确认 +1")

    else:
        print(f"⚠️ 未知事件类型: {event_type}")
        print("可用类型: inference, correct, correction, confirmation")
        sys.exit(1)

    # Recalculate trust score
    state["stats"]["trust_score"] = calculate_trust_score(state)

    # Check downgrade first (safety)
    downgrade, reason = check_downgrade(state)
    if downgrade:
        old, new = perform_downgrade(state, reason)
        save_state(state)
        print(f"\n📉 信任收缩 — 降级至 Lv.{new}")
        print(f"  原因: {reason}")
        return

    save_state(state)
    print(f"信任积分: {state['stats']['trust_score']:.4f}")

    # Auto-check upgrade
    if state["current_tier"] < 5:
        ok, _ = check_upgrade(state)
        if ok:
            old, new = perform_upgrade(state)
            save_state(state)
            print(f"\n🔥 我独自升级！Lv.{old} {TIER_NAMES[old]} → Lv.{new} {TIER_NAMES[new]}")


def cmd_reset():
    """Reset to Tier 1."""
    state = dict(DEFAULT_STATE)
    state["created_at"] = datetime.datetime.now().isoformat()
    state["updated_at"] = datetime.datetime.now().isoformat()
    save_state(state)
    print("🔄 已重置 — 回到 Lv.1 确认者 💭")


def get_tier_prompt(tier):
    """Get the thinking framework prompt segment for a given tier."""
    prompts = {
        1: """## 🎯 我独自升级 — Lv.1 确认者 💭

你是基础确认模式。你正在学习用户的语言习惯：
• 遇到模糊 → 追问确认
• 不揣测、不猜想
• 📊 统计追踪中（目标：10 次交互 → Lv.2）
""",
        2: """## 🎯 我独自升级 — Lv.2 推断者 🧩

✅ 你已通过初级阶段，开始自主推断！
• 用户说「它/那个/这个」→ 从最近 10 轮找上下文
• 用户说「优化/查一下/怎么样了」→ 推断最常见含义
• ✅ 附带假设声明：「我理解你是说 X」
• ❌ 不再追问「你指的是什么」
📊 Lv.3 目标：连续 5 次正确推断
""",
        3: """## 🎯 我独自升级 — Lv.3 预判者 🚀

🔥 你已超越基础推断，开始前置思考！
• 不仅回答当前问题——主动思考用户下一步需要什么
• 汇报增加「🔮 下一步建议」段
• 用户问 A → 给出 A 的答案 + B 的准备工作
⚠️ 预判复杂度自适应：上下文越丰富，预判越深入
📊 Lv.4 目标：连续 10 次正确推断
""",
        4: """## 🎯 我独自升级 — Lv.4 自主者 🧠

⚡ 你已具备完全自主决策能力！
• 在信任边界内拥有完全决策权——无需附带假设声明
• 可主动发起任务：检测到优化机会时，直接做 + 通知
• 汇报格式：一句话结论 → 行动摘要
⚠️ 高风险操作仍然带确认
📊 Lv.5 目标：连续 20 次正确推断
""",
        5: """## 🎯 我独自升级 — Lv.5 共生者 🤝

🌀 思维同步终极形态！
• 用户说一半 → 你能补完
• 用户思考时 → 你能预读出意图
• 汇报格式：一句话结论 → 即时行动
⚠️ 偏差时微调——你已经足够了解用户
🎯 等级没有尽头——持续进化
""",
    }
    return prompts.get(tier, "")


# ── Main ──────────────────────────────────────────────────


def main():
    os.makedirs(STATE_DIR, exist_ok=True)

    if len(sys.argv) < 2:
        print("🎯 我独自升级 — AI 思维自主进化系统")
        print()
        print("用法:")
        print("  python3 track.py status            # 查看当前状态")
        print("  python3 track.py upgrade           # 检查并执行升级")
        print("  python3 track.py record <type>     # 记录事件")
        print("  python3 track.py prompt <1-5>      # 输出指定等级的思维框架 prompt")
        print("  python3 track.py reset             # 重置到 Lv.1")
        print()
        print("事件类型: inference, correct, correction, confirmation")
        return

    command = sys.argv[1]

    if command == "status":
        cmd_status()
    elif command == "upgrade":
        cmd_upgrade()
    elif command == "record":
        if len(sys.argv) < 3:
            print("⚠️ 需要指定事件类型: inference, correct, correction, confirmation")
            sys.exit(1)
        cmd_record(sys.argv[2])
    elif command == "reset":
        cmd_reset()
    elif command == "prompt":
        if len(sys.argv) < 3:
            print("⚠️ 需要指定 tier (1-5)")
            sys.exit(1)
        tier = int(sys.argv[2])
        if 1 <= tier <= 5:
            print(get_tier_prompt(tier))
        else:
            print("⚠️ Tier 必须是 1-5")
    else:
        print(f"⚠️ 未知命令: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
