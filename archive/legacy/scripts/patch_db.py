import asyncio
from main import lifespan
from fastapi import FastAPI
import sys
sys.stdout.reconfigure(encoding='utf-8')

async def main():
    app = FastAPI()
    async with lifespan(app):
        print('Patch done')

if __name__ == '__main__':
    asyncio.run(main())