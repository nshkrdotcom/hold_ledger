"""Apply the maintained module-runner extension to the installed Lynx package."""
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def prepare() -> None:
    dependency = ROOT / 'deps/lynx'
    patch = ROOT / 'verification/patches/lynx-parallel-runner.patch'
    if not dependency.is_dir():
        return
    # Apply from the package root, even when it sits inside a Git worktree.
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(dependency.parent))
    command = ['git', 'apply']
    if subprocess.run([*command, '--reverse', '--check', str(patch)], cwd=dependency,
                      env=env, capture_output=True).returncode == 0:
        return
    subprocess.run([*command, '--check', str(patch)], cwd=dependency, env=env, check=True)
    subprocess.run([*command, str(patch)], cwd=dependency, env=env, check=True)


if __name__ == '__main__':
    prepare()
