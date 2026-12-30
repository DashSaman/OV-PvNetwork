import psutil
import time

from backend.logger import logger
from backend.schema.output import ServerInfo, ResponseModel


async def get_server_info() -> ServerInfo | ResponseModel:
    try:
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        return ServerInfo(
            cpu=psutil.cpu_percent(interval=None),
            memory_total=memory.total,
            memory_used=memory.used,
            memory_percent=memory.percent,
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
