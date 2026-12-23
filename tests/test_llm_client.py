from hr_toolkit import AsyncLLMClient
import httpx
import pytest

def make_flaky_handler(fail_times:int):
    calls={"count":0}
    def handler(request):
        calls["count"]+=1
        if calls["count"]<=fail_times:
            return httpx.Response(500)
        return httpx.Response(200,json={"text":"ok after retries"})
    return handler

@pytest.mark.asyncio
async def test_retry_logic():
    async with AsyncLLMClient(base_url="http://test") as client: #client 
        client._client=httpx.AsyncClient( 
            transport=httpx.MockTransport(make_flaky_handler(fail_times=2)),
            base_url="http://test",
    )
        result=await client.complete("hello")
        assert result=="ok after retries"

@pytest.mark.asyncio
async def test_pass_direct():
     async with AsyncLLMClient(base_url="http://test") as client:
         client._client=httpx.AsyncClient(
             transport=httpx.MockTransport(make_flaky_handler(fail_times=0)),
             base_url="http://test",
         )
         result=await client.complete("hello")
         assert result=="ok after retries"