# tenant-search

A multi-tenant embedding and semantic search service.

## Getting started

Requirements: Docker, kind, kubectl, Python 3.

```bash
git clone https://github.com/<your-username>/tenant-search.git
cd tenant-search
```

Setup and run instructions will be added as each piece lands. The first milestone is a working `/health` endpoint, a local Postgres with pgvector, and a script that embeds one sentence.

Possible later work: deploying to AWS EKS with Terraform, and a vLLM GPU mini-project.

## Results *(planned)*

Load-test numbers (latency percentiles at a given request rate, before and after each optimization) and failure-drill write-ups will go here as they are produced.