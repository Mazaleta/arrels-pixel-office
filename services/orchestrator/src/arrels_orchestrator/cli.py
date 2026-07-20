from __future__ import annotations

import asyncio
import json

from .config import Settings
from .openproject import OpenProjectClient
from .queue import WorkQueue
from .workday import WorkdayService


async def run_workday() -> dict:
    settings = Settings.from_env()
    queue = WorkQueue(settings.database_path)
    try:
        async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as client:
            return await WorkdayService(settings, client, queue).start()
    finally:
        queue.close()


def main() -> None:
    print(json.dumps(asyncio.run(run_workday()), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
