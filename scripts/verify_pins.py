#!/usr/bin/env python3
"""Fail if source/dependency/runtime versions differ from the repository pins."""
from __future__ import annotations

import json
import platform
import re
import subprocess
import sys

from provision import ROOT, PINS, local_env

LYNX_VERSION = "0.1.0"
LYNX_CHECKSUM = "f67219a26b66856fffa9e30f0ae9fcd1d2849b4694d31f10bb0fea83e4cdf751"
ELIXIR = "1.20.5"
OTP = "29.1.2"
UV = "0.12.6"
PYTHON = "3.13.15"


def command(argv: list[str], **env_overrides: str) -> str:
    env = dict(local_env(), **env_overrides)
    result = subprocess.run(argv, cwd=ROOT, env=env, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"Pinned command failed (exit {result.returncode}): {argv[0:2]}")
    return (result.stdout + result.stderr).strip()


def lynx_version() -> str:
    check = f"""
    dep = Enum.find(Mix.Dep.load_and_cache(), &(&1.app == :lynx))
    lock = Mix.Dep.Lock.read()[:lynx]

    with %Mix.Dep{{scm: Hex.SCM, requirement: "{LYNX_VERSION}"}} <- dep,
         {{:hex, :lynx, "{LYNX_VERSION}", _, _, _, "hexpm", "{LYNX_CHECKSUM}"}} <- lock,
         :ok <- Hex.SCM.lock_status(Keyword.put(dep.opts, :lock, lock)) do
      IO.write("{LYNX_VERSION}")
    else
      _ -> Mix.raise("Installed Lynx package or lock does not match the Hex release pin")
    end
    """
    return command(["mix", "run", "--no-compile", "--no-start", "--no-deps-check", "-e", check],
                   MIX_ENV="test")


def main() -> int:
    try:
        os_release = platform.freedesktop_os_release()
        if os_release.get("ID") != "ubuntu" or os_release.get("VERSION_ID") != "26.04" or platform.machine() != "x86_64":
            raise RuntimeError("Only Ubuntu 26.04 x86_64 is a claimed supported runner")
        if (ROOT / "lean-toolchain").read_text().strip() != PINS["lean_toolchain"]:
            raise RuntimeError("Lean pin drift")
        outputs = {
            "elixir": command(["elixir", "--version"]),
            "otp": command(["elixir", "-e",
                            "rel = :erlang.system_info(:otp_release) |> to_string(); "
                            "IO.write(File.read!(Path.join([to_string(:code.root_dir()), "
                            "\"releases\", rel, \"OTP_VERSION\"])))"]),
            "uv": command(["uv", "--version"]),
            "python": command(["uv", "run", "--locked", "python", "--version"]),
            "lean": command(["lean", "--version"]),
            "lake": command(["lake", "--version"]),
            "lynx": lynx_version(),
        }
        if ELIXIR not in outputs["elixir"] or "compiled with Erlang/OTP 29" not in outputs["elixir"]:
            raise RuntimeError("Elixir build version drift")
        if outputs["otp"].strip() != OTP:
            raise RuntimeError("Full OTP_VERSION mismatch")
        if f"uv {UV} " not in outputs["uv"]:
            raise RuntimeError("uv version drift")
        if outputs["python"] != f"Python {PYTHON}":
            raise RuntimeError("Python version drift")
        if not re.search(r"Lean \(version " + re.escape(PINS["lean"]["version"]) + r",", outputs["lean"]):
            raise RuntimeError("Lean version drift")
        if "Lake version 5.0.0" not in outputs["lake"]:
            raise RuntimeError("Lake version drift")
        print(json.dumps({"status": "PASS", "runtime": outputs, "platform": os_release}, indent=2))
        return 0
    except (RuntimeError, OSError, ValueError) as error:
        print(f"PIN CHECK FAILED: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
