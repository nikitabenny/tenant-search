from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def read_root():
    return {"status": "healthy"}

@app.post("/documents")
async def create_embeddings():
    pass  # TODO: implement
