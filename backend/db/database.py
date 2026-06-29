import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/securescan")
client = AsyncIOMotorClient(MONGO_URI)
db = client.get_default_database() # uses the db name in the URI

# Alternatively if using a specific db name:
# db = client.securescan
