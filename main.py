import os
from contextlib import asynccontextmanager

import asyncpg
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from pydantic import AwareDatetime, BaseModel

load_dotenv()

# Set by the server, never by the caller. Placeholder until auth exists.
TENANT_ID = os.environ["TENANT_ID"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = await asyncpg.create_pool(
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", os.environ["DB_USER"]),
    )
    yield
    await app.state.db.close()


app = FastAPI(lifespan=lifespan)


class DocumentIn(BaseModel):
    content: str
    published_at: AwareDatetime  # must include a timezone, e.g. 2026-12-01T09:00:00Z


@app.get("/health")
async def read_root():
    return {"status": "healthy"}


@app.post("/documents", status_code=201)
async def add_docs(doc: DocumentIn, request: Request):
    # 1. Store the document in Postgres as 'pending' and commit right away,
    #    so the row exists even if the Qdrant step below fails.
    async with request.app.state.db.acquire() as conn:
        async with conn.transaction():  # commits when this block exits
            document_id = await conn.fetchval(
                """
                INSERT INTO documents (tenant_id, content, published_at, status)
                VALUES ($1, $2, $3, 'pending')
                RETURNING id
                """,
                TENANT_ID,
                doc.content,
                doc.published_at,
            )

    # TODO: next steps (chunk, embed, upsert to Qdrant),
    #       then UPDATE documents SET status = 'indexed' WHERE id = document_id

    return {"id": document_id}
