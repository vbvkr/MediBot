from dotenv import load_dotenv
import os 
import time
from pinecone import Pinecone
from pinecone import ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from src.helper import load_pdf_files, filter_to_minimal_docs, text_split, donwload_embeddings, EMBEDDING_DIMENSION



load_dotenv()

PINECONE_API_KEY= os.getenv("PINECONE_API_KEY")
GROQ_API_KEY=os.getenv("GROQ_API_KEY")


extracted_data=load_pdf_files(data='data/')
filter_data= filter_to_minimal_docs(extracted_data)
text_chunk= text_split(filter_data)
embeddings=donwload_embeddings()

pc=Pinecone(api_key=PINECONE_API_KEY)

index_name="medical-chatbot"  

if not pc.has_index(index_name):
    pc.create_index(
        name=index_name, 
        dimension= EMBEDDING_DIMENSION,   #dimension of embeddings
        metric= "cosine",   #cosine similarity
        spec= ServerlessSpec(cloud="aws", region="us-east-1")
    )
    
index= pc.Index(index_name)



def push_records(index_name, embeddings, text_chunk=None, batch_size=500):
    #push records in batches; each chunk gets a fixed id, so re-running overwrites instead of duplicating

    docsearch = PineconeVectorStore.from_existing_index(
        index_name=index_name,
        embedding=embeddings
    )

    if text_chunk is None:
        print("text updated already")
        return docsearch

    for start in range(0, len(text_chunk), batch_size):
        batch = text_chunk[start:start + batch_size]
        ids = [f"chunk-{i}" for i in range(start, start + len(batch))]
        for attempt in range(10):
            try:
                docsearch.add_documents(batch, ids=ids)
                break
            except Exception as e:
                # Pinecone's free tier limits embedding tokens per minute: wait and retry
                if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                    print("rate limited, waiting 60s...")
                    time.sleep(60)
                else:
                    raise
        else:
            raise RuntimeError("upload kept getting rate limited")
        print(f"uploaded {start + len(batch)}/{len(text_chunk)} chunks", flush=True)

    return docsearch


# Upload only if the index doesn't already hold every chunk (new or partly uploaded),
# so re-running this script never re-embeds a complete index.
vector_count = index.describe_index_stats().total_vector_count
records = push_records(index_name, embeddings, text_chunk if vector_count < len(text_chunk) else None)
