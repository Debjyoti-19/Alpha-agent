import httpx
import asyncio

async def probe():
    bases = [
        "https://test-api.pacifica.fi/api/v1",
    ]
    
    endpoints = [
        "/account?account=7CDeBmHbaUrfvJKHB6o8FztK4QGcD1qaT1rkq75EEDow",
        "/profile?account=7CDeBmHbaUrfvJKHB6o8FztK4QGcD1qaT1rkq75EEDow",
        "/margin?account=7CDeBmHbaUrfvJKHB6o8FztK4QGcD1qaT1rkq75EEDow",
        "/subaccount/list?account=7CDeBmHbaUrfvJKHB6o8FztK4QGcD1qaT1rkq75EEDow",
        "/user/status?account=7CDeBmHbaUrfvJKHB6o8FztK4QGcD1qaT1rkq75EEDow",
        "/orders/open?account=7CDeBmHbaUrfvJKHB6o8FztK4QGcD1qaT1rkq75EEDow",
    ]
    
    async with httpx.AsyncClient() as client:
        for base in bases:
            for ep in endpoints:
                url = f"{base}{ep}"
                try:
                    resp = await client.get(url, timeout=5.0)
                    print(f"PROBE {url} -> {resp.status_code}")
                    if resp.status_code == 200:
                        print(f"SUCCESS! {url}")
                        print(f"Body: {resp.text[:100]}")
                    elif resp.status_code == 404:
                        print(f"PROBE {url} -> 404")
                    else:
                        print(f"PROBE {url} -> {resp.status_code}")
                        print(f"Body: {resp.text[:100]}")
                except Exception as e:
                    print(f"ERROR {url} -> {e}")

if __name__ == "__main__":
    asyncio.run(probe())
