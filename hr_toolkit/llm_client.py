import asyncio
import httpx
from dataclasses import dataclass
from typing import Any,AsyncGenerator

@dataclass
class AsyncLLMClient:
    base_url:str
    max_retries:int=3
    max_concurrent:int=3
    
    def __post_init__(self)-> None:
        self._client=httpx.AsyncClient(base_url=self.base_url) 
        self._sem=asyncio.Semaphore(self.max_concurrent)

    async def complete(self,prompt:str)-> str:
        async with self._sem:
            for attempt in range(self.max_retries):
                try:
                    response=await self._client.post("/complete",json={"prompt":prompt}) 
                    response.raise_for_status()
                    text=response.json( )["text"]
                    return str(text)
                except httpx.HTTPError:
                    if attempt==self.max_retries-1:
                        raise
                    await asyncio.sleep(attempt**2)
        raise RuntimeError("unreachable") #让mypy通过，加入的兜底条款，无意义
                    
    async def stream(self,prompt:str)->AsyncGenerator[str,None]:#AsyncGenerator[str, None]：str 是 yield 的类型，None 是 send() 的类型（此函数不用 send，所以是 None)
        async with self._sem:
            async with self._client.stream("POST","/stream",json={"prompt":prompt}) as response:
                response.raise_for_status()
                async for chunk in response.aiter_text():
                    yield chunk
                    
    async def __aenter__(self)-> "AsyncLLMClient": #或 from future import annotations
        return self
    
    async def __aexit__(self, *args:Any)->None:
        await self._client.aclose()