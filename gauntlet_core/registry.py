"""Every run is logged, including crashes."""

import datetime as dt
import hashlib
import json
import subprocess
from contextlib import contextmanager
from pathlib import Path


def git_state():
    def run(*args):
        done = subprocess.run(
            ["git", *args], capture_output=True, text=True, check=False
        )
        return done.stdout.strip()

    commit = run("rev-parse", "--short", "HEAD") or "unknown"
    return commit + ("+dirty" if run("status", "--porcelain", "-uno") else "")


@contextmanager
def logged_run(
    name,
    config,
    log="TRIALS.md",
    manifest="data_manifest/binance_klines.csv",
):
    source = Path(manifest)
    digest = (
        hashlib.sha256(source.read_bytes()).hexdigest()[:12]
        if source.exists()
        else "none"
    )
    commit = git_state()
    outcome = "ok"
    try:
        yield
    except BaseException as error:
        outcome = f"crash: {type(error).__name__}"
        raise
    finally:
        stamp = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        line = (
            f"- {stamp} | {name} | {json.dumps(config, sort_keys=True)} | "
            f"commit {commit} | manifest {digest} | {outcome}\n"
        )
        with Path(log).open("a", encoding="utf-8") as handle:
            handle.write(line)
