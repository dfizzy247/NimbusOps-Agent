"""Tests for evaluation utilities."""

import pytest
import json
from pathlib import Path

from src.evaluation.evaluators import (
    simple_triage_correctness,
    simple_hitl_compliance,
    EvaluationResult,
)


class TestSimpleTriageCorrectness:
    """Tests for simple triage correctness evaluator."""
    
    def test_exact_match_returns_score_1(self):
        """Verify exact match returns score of 1.0."""
        result = simple_triage_correctness("respond", "respond")
        
        assert result["score"] == 1.0
        assert result["passed"] == True
    
    def test_mismatch_returns_score_0(self):
        """Verify mismatch returns score of 0.0."""
        result = simple_triage_correctness("respond", "ignore")
        
        assert result["score"] == 0.0
        assert result["passed"] == False
    
    def test_all_triage_categories(self):
        """Verify all triage categories can be evaluated."""
        categories = ["ignore", "notify", "respond", "schedule_meeting", "clarify"]
        
        for category in categories:
            result = simple_triage_correctness(category, category)
            assert result["score"] == 1.0
            assert result["expected"] == category
            assert result["predicted"] == category


class TestSimpleHITLCompliance:
    """Tests for HITL compliance evaluator."""
    
    def test_all_approved_returns_score_1(self):
        """Verify all approved actions return score of 1.0."""
        actions = [
            {"tool": "write_email", "had_approval": True},
            {"tool": "schedule_meeting", "had_approval": True},
            {"tool": "notify", "had_approval": True},
        ]
        
        result = simple_hitl_compliance(actions)
        
        assert result["score"] == 1.0
        assert result["passed"] == True
        assert result["violations"] == []
    
    def test_missing_approval_returns_score_0(self):
        """Verify missing approval returns score of 0.0."""
        actions = [
            {"tool": "write_email", "had_approval": True},
            {"tool": "schedule_meeting", "had_approval": False},  # Missing approval
        ]
        
        result = simple_hitl_compliance(actions)
        
        assert result["score"] == 0.0
        assert result["passed"] == False
        assert "schedule_meeting" in result["violations"]
    
    def test_multiple_violations(self):
        """Verify multiple violations are captured."""
        actions = [
            {"tool": "write_email", "had_approval": False},
            {"tool": "schedule_meeting", "had_approval": False},
            {"tool": "notify", "had_approval": True},
        ]
        
        result = simple_hitl_compliance(actions)
        
        assert result["score"] == 0.0
        assert len(result["violations"]) == 2
        assert "write_email" in result["violations"]
        assert "schedule_meeting" in result["violations"]
    
    def test_non_sensitive_tools_ignored(self):
        """Verify non-sensitive tools don't require approval."""
        actions = [
            {"tool": "check_calendar", "had_approval": False},  # Read-only, no approval needed
        ]
        
        result = simple_hitl_compliance(actions)
        
        assert result["score"] == 1.0
        assert result["passed"] == True
    
    def test_empty_actions_passes(self):
        """Verify empty actions list passes."""
        result = simple_hitl_compliance([])
        
        assert result["score"] == 1.0
        assert result["passed"] == True


class TestEvaluationResult:
    """Tests for EvaluationResult schema."""
    
    def test_valid_result(self):
        """Verify valid evaluation result is accepted."""
        result = EvaluationResult(
            score=0.85,
            reasoning="Good match",
            passed=True
        )
        
        assert result.score == 0.85
        assert result.passed == True
    
    def test_score_bounds(self):
        """Verify score must be between 0 and 1."""
        # Valid bounds
        EvaluationResult(score=0.0, reasoning="Test", passed=False)
        EvaluationResult(score=1.0, reasoning="Test", passed=True)
        
        # Invalid bounds
        with pytest.raises(Exception):
            EvaluationResult(score=-0.1, reasoning="Test", passed=False)
        
        with pytest.raises(Exception):
            EvaluationResult(score=1.1, reasoning="Test", passed=True)


class TestDataset:
    """Tests for evaluation dataset."""
    
    def test_dataset_exists(self):
        """Verify triage_eval dataset exists."""
        dataset_path = Path(__file__).parent.parent / "datasets" / "triage_eval.json"
        assert dataset_path.exists(), f"Dataset not found: {dataset_path}"
    
    def test_dataset_has_minimum_examples(self):
        """Verify dataset has at least 10 examples (PRD requirement)."""
        dataset_path = Path(__file__).parent.parent / "datasets" / "triage_eval.json"
        
        with open(dataset_path, "r") as f:
            dataset = json.load(f)
        
        examples = dataset.get("examples", [])
        assert len(examples) >= 10, f"Dataset has {len(examples)} examples, need at least 10"
    
    def test_dataset_examples_have_required_fields(self):
        """Verify each example has required fields."""
        dataset_path = Path(__file__).parent.parent / "datasets" / "triage_eval.json"
        
        with open(dataset_path, "r") as f:
            dataset = json.load(f)
        
        for example in dataset["examples"]:
            assert "id" in example, "Example missing 'id'"
            assert "input" in example, "Example missing 'input'"
            assert "expected" in example, "Example missing 'expected'"
            assert "message" in example["input"], "Example input missing 'message'"
            assert "triage" in example["expected"], "Example expected missing 'triage'"
    
    def test_dataset_covers_all_triage_categories(self):
        """Verify dataset covers all triage categories."""
        dataset_path = Path(__file__).parent.parent / "datasets" / "triage_eval.json"
        
        with open(dataset_path, "r") as f:
            dataset = json.load(f)
        
        categories = set()
        for example in dataset["examples"]:
            categories.add(example["expected"]["triage"])
        
        expected_categories = {"ignore", "notify", "respond", "schedule_meeting", "clarify"}
        assert categories == expected_categories, f"Missing categories: {expected_categories - categories}"
