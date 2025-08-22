from config import OPENAI_API_KEY
from openai import AsyncOpenAI, OpenAIError

import sys
import asyncio
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

class OpenAiClient:
    def __init__(self):
        self._client = AsyncOpenAI(api_key=OPENAI_API_KEY)

    async def ask(self, user_message: str, system_prompt: str = "You are a helpful assistant") -> str:
        try:
            response = await self._client.chat.completions.create(
                model = "gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ]
            )
            return response.choices[0].message.content if response.choices else "Немає відповіді"
        except OpenAIError as e:
            print(e)

async def main():
    client = OpenAiClient()

    reply = await client.ask("Hi!")
    print(reply)

if __name__ == "__main__":
    asyncio.run(main())