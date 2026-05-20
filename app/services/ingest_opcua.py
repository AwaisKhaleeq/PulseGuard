# Minimal OPC UA poller example (reads a node periodically and posts to API)
import asyncio, os, datetime as dt
from asyncua import Client
import httpx

ENDPOINT = os.getenv("OPCUA_ENDPOINT", "opc.tcp://localhost:4840")
NODE_ID = os.getenv("OPCUA_NODE_ID", "ns=2;i=2")  # example
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
API_TOKEN = os.getenv("API_TOKEN")
MACHINE_ID = os.getenv("MACHINE_ID")
SENSOR_TYPE = os.getenv("SENSOR_TYPE", "vibration")

async def main():
    async with Client(url=ENDPOINT) as client:
        node = client.get_node(NODE_ID)
        while True:
            val = await node.get_value()
            payload = {
                "time": dt.datetime.utcnow().isoformat(),
                "machine_id": MACHINE_ID,
                "sensor_type": SENSOR_TYPE,
                "value": float(val),
            }
            headers = {"Authorization": f"Bearer {API_TOKEN}"} if API_TOKEN else {}
            async with httpx.AsyncClient() as http:
                await http.post(f"{API_URL}/ingest/measurement", json=payload, headers=headers)
            await asyncio.sleep(1.0)

if __name__ == "__main__":
    asyncio.run(main())
