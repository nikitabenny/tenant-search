#!/bin/sh
# Creates the "chunks" collection and its payload indexes in Qdrant.
# Safe to run repeatedly: the collection is only created if missing,
# and re-creating an existing payload index is a no-op.
set -eu

QDRANT_URL="${QDRANT_URL:-http://qdrant:6333}"
COLLECTION="chunks"

echo "Waiting for Qdrant at $QDRANT_URL ..."
until curl -sf "$QDRANT_URL/readyz" > /dev/null; do
  sleep 1
done

if curl -sf "$QDRANT_URL/collections/$COLLECTION/exists" | grep -q '"exists":true'; then
  echo "Collection '$COLLECTION' already exists, skipping creation."
else
  echo "Creating collection '$COLLECTION' ..."
  # dense: all-MiniLM-L6-v2 embeddings (384 dims, cosine)
  # sparse: BM25-style vectors; Qdrant applies IDF at query time
  curl -sf -X PUT "$QDRANT_URL/collections/$COLLECTION" \
    -H 'Content-Type: application/json' \
    -d '{
      "vectors": {
        "dense": { "size": 384, "distance": "Cosine" }
      },
      "sparse_vectors": {
        "sparse": { "modifier": "idf" }
      }
    }'
  echo
fi

create_index() {
  echo "Payload index: $1 ($2)"
  curl -sf -X PUT "$QDRANT_URL/collections/$COLLECTION/index?wait=true" \
    -H 'Content-Type: application/json' \
    -d "{\"field_name\": \"$1\", \"field_schema\": \"$2\"}" > /dev/null
}

create_index document_id  integer
create_index tenant_id    keyword
create_index published_at datetime
create_index ticker       keyword
create_index filing_type  keyword
create_index section      keyword

echo "Qdrant init done."
