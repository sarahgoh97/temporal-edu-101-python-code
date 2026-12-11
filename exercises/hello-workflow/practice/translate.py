import urllib

import aiohttp
import requests
from temporalio import activity
from temporalio.exceptions import ApplicationError


@activity.defn
async def greet_in_french(name: str) -> str:
    return f"Bonjour {name}!"

class TranslateActivities:
    def __init__(self, session: aiohttp.ClientSession):
        self.session = session

    @activity.defn
    async def greet_in_spanish(self, name: str) -> str:
        greeting = await self.call_service_async("get-spanish-greeting", name)
        return greeting

    @activity.defn
    async def farewell_in_spanish(self, name: str) -> str:
        greeting = await self.call_service_async("get-spanish-farewell", name)
        return greeting
    
    @activity.defn
    def thank_you_in_spanish(self, name: str) -> str:
        thank_you = self.call_service_sync("get-spanish-thank-you", name)
        return thank_you

    # Utility method for making calls to the microservices asynchronously
    async def call_service_async(self, stem: str, name: str) -> str:
        base = f"http://localhost:9999/{stem}"
        url = f"{base}?name={urllib.parse.quote(name)}"

        async with self.session.get(url) as response:
            translation = await response.text()

            if response.status >= 400:
                raise ApplicationError(
                    f"HTTP Error {response.status}: {translation}",
                    # We want to have Temporal automatically retry 5xx but not 4xx
                    non_retryable=response.status < 500,
                )

            return translation

    # Utility method for making calls to the microservices synchronously
    def call_service_sync(self, stem: str, name: str) -> str:
        base = f"http://localhost:9999/{stem}"
        url = f"{base}?name={urllib.parse.quote(name)}"

        response = requests.get(url)
        return response.text