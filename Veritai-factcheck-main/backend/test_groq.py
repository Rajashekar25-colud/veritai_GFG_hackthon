import httpx
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GROQ_API_KEY")

async def test_groq_connection(use_ipv4=False):
    print(f"\nTesting Groq Connection (Force IPv4: {use_ipv4})")
    url = "https://api.groq.com/openai/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    
    transport = None
    if use_ipv4:
        # One way to force IPv4 in httpx
        transport = httpx.AsyncHTTPTransport(local_address="0.0.0.0")
    
    try:
        async with httpx.AsyncClient(transport=transport, timeout=10) as client:
            resp = await client.get(url, headers=headers)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                print("Connection SUCCESSFUL")
            else:
                print(f"Connection FAILED: {resp.text}")
    except Exception as e:
        print(f"Error: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_groq_connection(use_ipv4=False))
    asyncio.run(test_groq_connection(use_ipv4=True))
