"""
Pytest integration for CI/CD.
Run with: pytest test_evals.py -v
"""
import pytest
from google.adk.evaluation.agent_evaluator import AgentEvaluator


@pytest.mark.parametrize("eval_file", [
    "evals/evalset1.evalset.json",
])
@pytest.mark.asyncio
async def test_agent_trajectory(eval_file):
    """
    Test that agent follows expected tool trajectory.
    This ensures routing and tool selection work correctly.
    """
    results = await AgentEvaluator.evaluate(
        agent_module=".",
        eval_dataset_file_path_or_dir=eval_file,
    )
    
    # Check trajectory scores
    for result in results:
        trajectory_score = result.get("tool_trajectory_avg_score", 0)
        assert trajectory_score >= 0.8, (
            f"Trajectory score {trajectory_score} below threshold 0.8 "
            f"for test {result.get('id', 'unknown')}"
        )


@pytest.mark.parametrize("eval_file", [
    "evals/evalset1.evalset.json",
])
@pytest.mark.asyncio
async def test_agent_response_quality(eval_file):
    """
    Test that agent responses match expected quality.
    This ensures final answers are correct and well-formed.
    """
    results = await AgentEvaluator.evaluate(
        agent_module=".",
        eval_dataset_file_path_or_dir=eval_file,
    )
    
    # Check response scores
    for result in results:
        response_score = result.get("response_match_score", 0)
        assert response_score >= 0.5, (
            f"Response score {response_score} below threshold 0.5 "
            f"for test {result.get('id', 'unknown')}"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
