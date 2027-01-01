import subprocess  # noqa: S404
from pathlib import Path

import pytest
from jinja2 import Environment


def _git(*args: str) -> None:
    subprocess.check_call(  # noqa: S603
        [  # noqa: S607
            'git',
            '-c',
            'user.name=Test',
            '-c',
            'user.email=test@example.org',
            *args,
        ],
    )


def test_git_tag(
    environment: Environment,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Resolve the nearest reachable tag at render time."""
    monkeypatch.chdir(tmp_path)
    _git('init')
    _git('commit', '--allow-empty', '-m', 'first')
    template = environment.from_string('{% gittag %}')
    with pytest.raises(subprocess.CalledProcessError):
        template.render()
    _git('tag', 'v1')
    _git('commit', '--allow-empty', '-m', 'second')
    assert template.render() == 'v1'
    _git('tag', '-a', 'v2', '-m', 'release')
    assert template.render() == 'v2'
