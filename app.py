from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from src.helper import donwload_embeddings
from langchain_pinecone import PineconeVectorStore
from langchain_groq import ChatGroq
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from src.prompt import *
import os 
from dotenv import load_dotenv

app =Flask(__name__, template_folder='templates')

# allow the GitHub Pages front end to call the API from another origin
CORS(app, resources={r"/get": {"origins": os.getenv("ALLOWED_ORIGINS", "https://vbvkr.github.io").split(",")}})


load_dotenv()

# strip stray whitespace/newlines (easy to paste into a hosting dashboard by accident)
for key in ("PINECONE_API_KEY", "GROQ_API_KEY"):
    if os.getenv(key):
        os.environ[key] = os.environ[key].strip()

PINECONE_API_KEY= os.getenv("PINECONE_API_KEY")
GROQ_API_KEY=os.getenv("GROQ_API_KEY")

embeddings= donwload_embeddings()

index_name="medical-chatbot" 

docsearch = PineconeVectorStore.from_existing_index(
    index_name=index_name,
    embedding=embeddings
)


retriever=docsearch.as_retriever(search_type= "similarity", search_kwargs={"k":3}) #return 3 releavmt responses

chatmodel= ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
                    temperature=0.3
                    )

prompt= ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "{input}"),
    ]
)

question_answer_chain= create_stuff_documents_chain(chatmodel, prompt)
rag_chain= create_retrieval_chain(retriever, question_answer_chain)



@app.route('/')
def index():
    return render_template('frontpage.html')

@app.route('/get', methods=['POST'])
def chat():
    data = request.get_json()
    msg=data["message"]
    print(msg)
    response=rag_chain.invoke({"input": msg})
    
    return jsonify({
        "response": response["answer"]
                })
    
    
    
if __name__=='__main__':
    port = int(os.getenv("PORT", 8080))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
