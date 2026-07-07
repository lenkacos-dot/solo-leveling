#!/usr/bin/env python3
"""Basic unit tests for the track engine."""

import sys
import os
import json
import tempfile
import shutil
import pytest

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import track


class TestTrustScore:
    def test_trust_score_zero(self):
        state = track.DEFAULT_STATE.copy()
        state["stats"] = {
            "total_interactions": 0,
            "inferences": 0,
            "correct_inferences": 0,
            "corrections": 0,
            "confirmations": 0,
            "consecutive_correct": 0,
            "trust_score": 0.0,
        }
        score = track.calculate_trust_score(state)
        assert score == 0.0

    def test_trust_score_with_confirmations(self):
        state = track.DEFAULT_STATE.copy()
        state["stats"] = {
            "total_interactions": 5,
            "inferences": 5,
            "correct_inferences": 3,
            "corrections": 0,
            "confirmations": 3,
            "consecutive_correct": 2,
            "trust_score": 0.0,
        }
        score = track.calculate_trust_score(state)
        # base = 3/(3+0+1) = 0.75
        # bonus = (2/(2+10)) * 0.2 = 0.03333...
        expected = 0.75 + (2 / 12) * 0.2  # = 0.7833
        assert score == pytest.approx(expected, 0.0001)

    def test_trust_score_with_corrections(self):
        state = track.DEFAULT_STATE.copy()
        state["stats"] = {
            "total_interactions": 5,
            "inferences": 5,
            "correct_inferences": 2,
            "corrections": 2,
            "confirmations": 1,
            "consecutive_correct": 0,
            "trust_score": 0.0,
        }
        score = track.calculate_trust_score(state)
        # (1 * 1.0 + 0 * 1.5) / (1 + 2 + 1) = 1 / 4 = 0.25
        assert score == 0.25


class TestUpgradeConditions:
    def test_tier1_to_tier2_interactions_met(self):
        state = track.DEFAULT_STATE.copy()
        state["current_tier"] = 1
        state["stats"] = {
            "total_interactions": 10,
            "inferences": 10,
            "correct_inferences": 5,
            "corrections": 0,
            "confirmations": 5,
            "consecutive_correct": 0,
            "trust_score": 0.6,
        }
        ok, conditions = track.check_upgrade(state)
        assert ok is True

    def test_tier2_to_tier3_needs_consecutive(self):
        state = track.DEFAULT_STATE.copy()
        state["current_tier"] = 2
        state["stats"] = {
            "total_interactions": 20,
            "inferences": 20,
            "correct_inferences": 10,
            "corrections": 1,
            "confirmations": 10,
            "consecutive_correct": 3,
            "trust_score": 0.8,
        }
        ok, conditions = track.check_upgrade(state)
        assert ok is False  # consecutive_correct = 3 < 5

    def test_tier2_to_tier3_correction_ratio_blocks(self):
        state = track.DEFAULT_STATE.copy()
        state["current_tier"] = 2
        state["stats"] = {
            "total_interactions": 20,
            "inferences": 20,
            "correct_inferences": 10,
            "corrections": 5,
            "confirmations": 5,
            "consecutive_correct": 5,
            "trust_score": 0.8,
        }
        ok, conditions = track.check_upgrade(state)
        # corrections/confirmations = 5/5 = 1.0 > 1/3
        assert ok is False

    def test_tier2_to_tier3_all_met(self):
        state = track.DEFAULT_STATE.copy()
        state["current_tier"] = 2
        state["stats"] = {
            "total_interactions": 20,
            "inferences": 20,
            "correct_inferences": 10,
            "corrections": 1,
            "confirmations": 10,
            "consecutive_correct": 5,
            "trust_score": 0.8,
        }
        ok, conditions = track.check_upgrade(state)
        assert ok is True


class TestDowngrade:
    def test_downgrade_trust_drop(self):
        state = track.DEFAULT_STATE.copy()
        state["current_tier"] = 3
        state["stats"] = {
            "total_interactions": 20,
            "inferences": 20,
            "correct_inferences": 10,
            "corrections": 5,
            "confirmations": 5,
            "consecutive_correct": 0,
            "trust_score": 0.6,  # Lv.3 threshold is 0.75, 0.75 - 0.1 = 0.65
        }
        downgrade, reason = track.check_downgrade(state)
        assert downgrade is True
        assert "trust_score dropped" in reason

    def test_downgrade_correction_rate(self):
        state = track.DEFAULT_STATE.copy()
        state["current_tier"] = 3
        state["stats"] = {
            "total_interactions": 10,
            "inferences": 10,
            "correct_inferences": 2,
            "corrections": 5,
            "confirmations": 2,
            "consecutive_correct": 0,
            "trust_score": 0.8,
        }
        downgrade, reason = track.check_downgrade(state)
        # corrections/(corrections+confirmations) = 5/7 > 0.5
        assert downgrade is True
        assert "correction rate" in reason

    def test_no_downgrade_at_tier1(self):
        state = track.DEFAULT_STATE.copy()
        state["current_tier"] = 1
        state["stats"]["trust_score"] = 0.0
        downgrade, reason = track.check_downgrade(state)
        assert downgrade is False


class TestStateIO:
    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp()
        self.original_state_file = track.STATE_FILE
        track.STATE_FILE = os.path.join(self.tmpdir, "tier_state.json")
        track.STATE_DIR = self.tmpdir

    def teardown_method(self):
        track.STATE_FILE = self.original_state_file
        track.STATE_DIR = os.path.dirname(self.original_state_file)
        shutil.rmtree(self.tmpdir)

    def test_load_default_state(self):
        state = track.load_state()
        assert state["current_tier"] == 1
        assert state["stats"]["trust_score"] == 0.0
        assert "created_at" in state

    def test_save_and_load(self):
        state = track.load_state()
        state["stats"]["confirmations"] = 5
        track.save_state(state)

        loaded = track.load_state()
        assert loaded["stats"]["confirmations"] == 5


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
