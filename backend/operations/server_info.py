import psutil
import time

from backend.logger import logger
from backend.schema.output import ServerInfo, ResponseModel


async def get_server_info() -> ServerInfo | ResponseModel:
    try:
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        try:
            swap = psutil.swap_memory()
        except (OSError, NotImplementedError, AttributeError):
            swap = None
        return ServerInfo(
            cpu=psutil.cpu_percent(interval=None),
            memory_total=memory.total,
            memory_used=memory.used,
            memory_percent=memory.percent,
            swap_total=swap.total if swap is not None else None,
            swap_used=swap.used if swap is not None else None,
            swap_percent=swap.percent if swap is not None and swap.total else None,
            disk_total=disk.total,
            disk_used=disk.used,
            disk_percent=disk.percent,
            uptime=int(time.time() - psutil.boot_time()),
        )
    except Exception as e:
        logger.error(f"error when get server info: {e}")
        return ResponseModel(
            success=False,
            msg="error when get server info, please check the logs",
            data=None,
        )
