"""Per-test-folder fixtures: wire baseline root once."""
import pytest
from pathlib import Path
from utils.matchers import set_baseline_root


@pytest.fixture(scope="session", autouse=True)
def _baseline_root(templates_dir):
    """Inherit templates_dir (../assets/airtest/) from parent conftest."""
    set_baseline_root(templates_dir)
    yield
