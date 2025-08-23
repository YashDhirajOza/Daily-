from langchain.text_splitter import RecursiveCharacterTextSplitter 
from langchain.embeddings import HuggingFaceEmbedding 
from langchain.vectorstores import Chroma 
from langchain.documents_loaders import TextLoader 
# step 1 loading the sample data from text of file 
loader = TextLoader("sample.txt") 
docs= loader.load()
# now that document has been loaded now we have to chuck it 
text_splitter= RecursiceCharacterTextSplitter(chunk_size=500, chunk_overlap=50,     separators=["\n\n", "\n", " ", ""]  # Priority: paragraphs, lines, etc.
)
chunks=text_splitter.split_documents(documents)

# now we will make embeddfing 
embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2") 
# now we will load this embedding into our vector database 
# which is chroma 

# Step 4: Load into vector database (Chroma)
vector_db = Chroma.from_documents(
    documents=chunks,
    embedding=embedding_model,
    persist_directory="./chroma_db"  # Save to disk
)

# Optional: Query to test
query = "Your sample query here"
results = vector_db.similarity_search(query, k=3)  # Retrieve top 3 chunks
print(results)  # Outputs relevant chunks with metadata
