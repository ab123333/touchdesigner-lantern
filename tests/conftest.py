"""Keep the same geometry available for a fresh Git LFS checkout and a loose UE build."""
from pathlib import Path
from runpy import run_path

import pytest


@pytest.fixture(scope="session", autouse=True)
def coast_payloads(request):
    root = Path(__file__).resolve().parents[1]
    # Only geometry readers need to materialise a cold checkout. Other tests
    # (including the installation tests) run independently of the game data.
    readers = {"test_court_mount.py", "test_court_pose.py", "test_court_surfaces.py"}
    if (root/"Court/Volumes").is_dir() and any(test.path.name in readers for test in request.session.items):
        run_path(str(root/"touchdesigner/storybook/sump/restore.py"))["prepare_court"](root/"Court")
