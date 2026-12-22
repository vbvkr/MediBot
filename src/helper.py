from typing import List
from langchain_core.documents import Document
from langchain_pinecone import PineconeEmbeddings



#Extract text from pdf files 

def load_pdf_files(data):
    # imported here so the web app doesn't need the PDF libraries
    from langchain_community.document_loaders import PyMuPDFLoader, DirectoryLoader

    loader=DirectoryLoader(
        data, 
        glob="*.pdf", 
        loader_cls= PyMuPDFLoader
    )
    
    documents= loader.load()
    return documents



# given a set of data return only source in the metadata and the original page content 
 
def filter_to_minimal_docs(docs: List[Document])-> List[Document]:
    ## returns only the source na dthe original content
    print(len(docs))
    print(type(docs))
    
    minimal_docs: List[Document]=[]
    for doc in docs:
        src= doc.metadata.get("source")
        minimal_docs.append(
            Document(
                page_content=doc.page_content, 
                metadata={"source":src}
            )
        )
    return minimal_docs



# split data into text chunks 

def text_split(minimal_docs):
    from langchain.text_splitter import RecursiveCharacterTextSplitter

    text_splitter=RecursiveCharacterTextSplitter(
        chunk_size= 500,
        chunk_overlap=20
    )
    
    texts_chunk= text_splitter.split_documents(minimal_docs)
    return texts_chunk



# embedding model hosted by Pinecone (no local model download, keeps the app light)

EMBEDDING_MODEL = "multilingual-e5-large"
EMBEDDING_DIMENSION = 1024


def donwload_embeddings():
    #return the Pinecone-hosted embedding model (reads PINECONE_API_KEY from the environment)

    embeddings= PineconeEmbeddings(
        model=EMBEDDING_MODEL
    )

    return embeddings