import asyncio

import aiohttp
from greeting import GreetSomeone
from temporalio.client import Client
from temporalio.worker import Worker
from translate import TranslateActivities


async def main():
    client = await Client.connect("localhost:7233", namespace="default")

    # Run the worker
    async with aiohttp.ClientSession() as session:
        activities = TranslateActivities(session)
        worker = Worker(
            # TODO: modify the statement below to specify the task queue name
            client,
            task_queue="greeting-tasks",
            workflows=[GreetSomeone],
            activities=[activities.greet_in_spanish],
        )
        print("Starting worker...")
        await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
