"""Temporal worker entrypoint (execution plane).

Run with: `python -m src.worker.run`
Registers the MissionWorkflow and its activities on the task queue.
Sync activities run in a thread pool (they do blocking DB IO).
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor

from temporalio.worker import Worker

from src.config import get_settings
from src.infrastructure.temporal.client import connect
from src.worker.activities.mission_activities import ALL_ACTIVITIES
from src.worker.workflows.mission_workflow import MissionWorkflow


async def main() -> None:
    settings = get_settings()
    client = await connect()
    print(f"[worker] connected to Temporal, task_queue={settings.temporal_task_queue}")
    with ThreadPoolExecutor(max_workers=8) as executor:
        worker = Worker(
            client,
            task_queue=settings.temporal_task_queue,
            workflows=[MissionWorkflow],
            activities=ALL_ACTIVITIES,
            activity_executor=executor,
        )
        print("[worker] running — Ctrl+C to stop")
        await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
