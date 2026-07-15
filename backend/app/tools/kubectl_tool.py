import asyncio
from app.core.logging import log


async def restart_deployment(namespace: str, deployment: str, dry_run: bool = True) -> str:
    cmd = ["kubectl", "-n", namespace, "rollout", "restart", f"deployment/{deployment}"]
    if dry_run:
        log.info(f"[dry-run] would execute: {' '.join(cmd)}")
        return f"[dry-run] {' '.join(cmd)}"

    process = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    if process.returncode != 0:
        raise RuntimeError(stderr.decode())
    return stdout.decode()
