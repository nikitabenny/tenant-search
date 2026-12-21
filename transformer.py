from sentence_transformers import SentenceTransformer
sentences = ["Each sentence is converted"]

model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
embeddings = model.encode(sentences)
print((embeddings.shape)) #(1, 384) --> 1 sentence, 384 dimensions


