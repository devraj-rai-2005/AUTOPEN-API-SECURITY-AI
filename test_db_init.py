# test_db_init.py
import asyncio
from backend.database.session import init_db, engine

async def main():
    print("Testing DB initialization...")
    await init_db()
    print("Database tables created successfully!")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())