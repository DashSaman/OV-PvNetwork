"""Only reusable aggregate fields leave the private job journals."""
import heapq
import json
import re

from backend.node import deploy
from backend.routers import backups


def recent_jobs():
    def candidates():
        for directory, pattern, is_restore in (
            (backups.JOB_ROOT, "*/job.json", True), (deploy.JOB_DIR, "*.json", False)
        ):
            for path in directory.glob(pattern):
                try:
                    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
                        continue
                    if is_restore and not backups.JOB_ID_RE.fullmatch(path.parent.name):
                        continue
                    info = path.stat()
                    if info.st_size <= 1024**2:
                        yield info.st_mtime_ns, path, is_restore
                except OSError:
                    continue

    result = []
    for _, path, is_restore in heapq.nlargest(24, candidates()):
        try:
            if is_restore:
                data = json.loads(path.read_text(encoding="utf-8"))
            else:
                data = deploy.get_deploy_job(path.stem)
            if not data or data.get("state") not in {"queued", "running", "succeeded", "failed"}:
                continue
            stage = data.get("step") or data.get("stage", "")
            if not isinstance(stage, str) or not re.fullmatch("[a-z_]{1,48}", stage):
                stage = "unknown"
            kind = "restore" if is_restore else "transfer" if data.get("host") == "transfer" else "node"
            result.append({"kind": kind, "stage": stage, "state": data["state"],
                           "updated_at": int(data.get("updated_at") or path.stat().st_mtime),
                           "progress": max(0, min(100, int(data["progress"])))})
        except (OSError, KeyError, TypeError, ValueError, AttributeError):
            continue
    return result
