from pathlib import Path


def test_project_directories_exist():
    project_root = Path(__file__).resolve().parent.parent

    assert (project_root / "app").is_dir()
    assert (project_root / "src").is_dir()
    assert (project_root / "config").is_dir()
    assert (project_root / "tests").is_dir()
