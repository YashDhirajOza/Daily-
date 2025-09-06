# Install required packages

# Core imports
import os
import chromadb
from dotenv import load_dotenv
from pathlib import Path
from typing import List, Dict, Any

# LangChain imports
from langchain.text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# Alternative: Use local embeddings
from langchain_community.embeddings import SentenceTransformerEmbeddings

load_dotenv()
class DocumentProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def load_documents(self, document_paths: List[str]) -> List[Dict]:
        """Load documents from various file types"""[70][72][27]
        documents = []
        
        for path in document_paths:
            file_path = Path(path)
            
            if file_path.suffix.lower() == '.pdf':
                loader = PyPDFLoader(str(file_path))
                docs = loader.load()
            elif file_path.suffix.lower() == '.txt':
                loader = TextLoader(str(file_path))
                docs = loader.load()
            else:
                print(f"Unsupported file type: {file_path.suffix}")
                continue
                
            # Add source metadata
            for doc in docs:
                doc.metadata['source_file'] = file_path.name
                doc.metadata['file_type'] = file_path.suffix
                
            documents.extend(docs)
        
        return documents
    
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """Split documents into manageable chunks"""[2][3]
        return self.text_splitter.split_documents(documents)
    
    def process_batch(self, file_paths: List[str]) -> List[Dict]:
        """Complete processing pipeline"""
        documents = self.load_documents(file_paths)
        chunks = self.chunk_documents(documents)
        
        print(f"Processed {len(documents)} documents into {len(chunks)} chunks")
        return chunks

class ChromaVectorStore:
    def __init__(self,persist_directory: str = "./chroma_db", collection_name: str = "document_qa", 
                 embedding_model: str = "all-MiniLM-L6-v2"):
        
        # Initialize embeddings (local model for privacy)
        self.embeddings = SentenceTransformerEmbeddings(
            model_name=embedding_model,
            # final_device= check whether the cuda is present or not 
            model_kwargs={'device': 'final_device'}  # Use 'cuda' if GPU available
        )
        
        # Initialize persistent ChromaDB client
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection_name = collection_name
        self.vectorstore = None
        
    def create_vectorstore(self, documents: List[Dict]) -> None:
        """Create vector store from documents with batch processing"""[34][25][28]
        
        # Handle large document batches efficiently
        batch_size = 1000  # Adjust based on your system capacity
        
        if len(documents) > batch_size:
            print(f"Processing {len(documents)} documents in batches of {batch_size}")
            
            # Create initial vectorstore with first batch
            self.vectorstore = Chroma.from_documents(
                documents=documents[:batch_size],
                embedding=self.embeddings,
                persist_directory=persist_directory,
                collection_name=self.collection_name
            )
            
            # Add remaining documents in batches
            for i in range(batch_size, len(documents), batch_size):
                batch = documents[i:i + batch_size]
                self.vectorstore.add_documents(batch)
                print(f"Processed batch {i//batch_size + 1}")
                
        else:
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=persist_directory,
                collection_name=self.collection_name
            )
        
        print(f"Vector store created with {len(documents)} document chunks")
    
    def load_existing_vectorstore(self, persist_directory: str) -> None:
        """Load existing vector store"""[4][41]
        self.vectorstore = Chroma(
            persist_directory=persist_directory,
            embedding_function=self.embeddings,
            collection_name=self.collection_name
        )

class AdvancedChromaStore:
    def __init__(self):
        # Configure ChromaDB for optimal performance
        self.client = chromadb.PersistentClient(
            path="./advanced_chroma_db",
            settings=chromadb.Settings(
                anonymized_telemetry=False,
                is_persistent=True
            )
        )
    
    def create_optimized_collection(self, name: str):
        """Create collection with optimized HNSW settings"""[36][42]
        return self.client.get_or_create_collection(
            name=name,
            metadata={
                "hnsw:space": "cosine",
                "hnsw:construction_ef": 200,
                "hnsw:M": 16,
                "hnsw:search_ef": 100,
                "hnsw:num_threads": 4
            }
        )
    
    def add_documents_with_metadata(self, collection, documents: List[Dict]):
        """Add documents with rich metadata for filtering"""[19][43]
        ids = []
        texts = []
        metadatas = []
        
        for i, doc in enumerate(documents):
            ids.append(f"doc_{i}")
            texts.append(doc.page_content)
            
            # Enhanced metadata for filtering
            metadata = {
                "source": doc.metadata.get('source_file', 'unknown'),
                "page": doc.metadata.get('page', 0),
                "chunk_index": i,
                "doc_type": doc.metadata.get('file_type', 'txt'),
                "content_length": len(doc.page_content)
            }
            metadatas.append(metadata)
        
        # Batch insert with proper sizing
        batch_size = 5000  # ChromaDB limit consideration
        for i in range(0, len(ids), batch_size):
            batch_ids = ids[i:i + batch_size]
            batch_texts = texts[i:i + batch_size]
            batch_metadata = metadatas[i:i + batch_size]
            
            collection.add(
                ids=batch_ids,
                documents=batch_texts,
                metadatas=batch_metadata
            )

class DocumentQASystem:
    def __init__(self, 
                 vectorstore,
                 llm_model: str = "gpt-4",
                 temperature: float = 0.1):
        
        self.vectorstore = vectorstore
        
        # Initialize LLM
        if "gpt" in llm_model:
            self.llm = ChatOpenAI(
                model=llm_model,
                temperature=temperature,
                openai_api_key=os.getenv("OPENAI_API_KEY")
            )
        
        # Create retrieval-based QA chain
        self.qa_chain = self._create_qa_chain()
    
    def _create_qa_chain(self):
        """Create the QA chain with custom prompt"""[51][2]
        
        # Custom prompt template
        prompt_template = """You are a helpful assistant that answers questions based on the provided context. 
        Use only the information from the context to answer the question. If you cannot find the answer in the context, 
        say "I don't have enough information to answer this question based on the provided documents."

        Context: {context}

        Question: {question}

        Answer: """
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        # Create retrieval QA chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(
                search_kwargs={"k": 5}  # Retrieve top 5 most relevant chunks
            ),
            chain_type_kwargs={"prompt": PROMPT},
            return_source_documents=True
        )
        
        return qa_chain
    
    def ask_question(self, question: str) -> Dict[str, Any]:
        """Ask a question and get answer with sources"""
        result = self.qa_chain.invoke({"query": question})
        
        # Format response with source information
        response = {
            "question": question,
            "answer": result["result"],
            "sources": []
        }
        
        for doc in result["source_documents"]:
            source_info = {
                "content": doc.page_content[:200] + "...",
                "source": doc.metadata.get('source_file', 'Unknown'),
                "page": doc.metadata.get('page', 'N/A')
            }
            response["sources"].append(source_info)
        
        return response

### Advanced QA with Filtering

class AdvancedQASystem(DocumentQASystem):
    def search_with_filters(self, 
                          question: str, 
                          file_types: List[str] = None,
                          sources: List[str] = None,
                          k: int = 5) -> Dict[str, Any]:
        """Search with metadata filtering"""[44][45]
        
        # Build filter conditions
        filter_conditions = {}
        if file_types:
            filter_conditions["doc_type"] = {"$in": file_types}
        if sources:
            filter_conditions["source"] = {"$in": sources}
        
        # Create filtered retriever
        filtered_retriever = self.vectorstore.as_retriever(
            search_kwargs={
                "k": k,
                "filter": filter_conditions
            }
        )
        
        # Get filtered results
        relevant_docs = filtered_retriever.get_relevant_documents(question)
        
        # Generate answer using filtered context
        context = "\n\n".join([doc.page_content for doc in relevant_docs])
        
        prompt = f"""Based on the following context, answer the question.
        
        Context: {context}
        
        Question: {question}
        
        Answer:"""
        
        answer = self.llm.predict(prompt)
        
        return {
            "question": question,
            "answer": answer,
            "sources": [{"source": doc.metadata.get('source_file'), 
                        "content": doc.page_content[:150] + "..."} 
                       for doc in relevant_docs]
        }
class PersonalDocumentQA:
    def __init__(self, 
                 documents_folder: str,
                 persist_directory: str = "./document_qa_db"):
        
        self.documents_folder = documents_folder
        self.persist_directory = persist_directory
        
        # Initialize components
        self.processor = DocumentProcessor()
        self.vector_store = ChromaVectorStore(persist_directory)
        self.qa_system = None
        
    def setup_system(self, force_rebuild: bool = False):
        """Setup the complete QA system"""
        
        # Check if vector store exists
        if os.path.exists(self.persist_directory) and not force_rebuild:
            print("Loading existing vector store...")
            self.vector_store.load_existing_vectorstore(self.persist_directory)
        else:
            print("Creating new vector store...")
            # Process all documents in folder
            document_files = []
            for ext in ['*.pdf', '*.txt']:
                document_files.extend(Path(self.documents_folder).glob(ext))
            
            document_paths = [str(f) for f in document_files]
            print(f"Found {len(document_paths)} documents")
            
            # Process documents
            chunks = self.processor.process_batch(document_paths)
            
            # Create vector store
            self.vector_store.create_vectorstore(chunks)
        
        # Initialize QA system
        self.qa_system = DocumentQASystem(self.vector_store.vectorstore)
        print("Document QA System ready!")
    
    def ask(self, question: str) -> Dict[str, Any]:
        """Ask a question about your documents"""
        if not self.qa_system:
            raise ValueError("System not initialized. Call setup_system() first.")
        
        return self.qa_system.ask_question(question)
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        collection = self.vector_store.vectorstore._collection
        return {
            "total_documents": collection.count(),
            "collection_name": collection.name,
            "embedding_model": "all-MiniLM-L6-v2"
        }

# Usage example
def main():
    # Initialize the system
    qa_system = PersonalDocumentQA(
        documents_folder="./my_documents",
        persist_directory="./my_qa_db"
    )
    
    # Setup system (processes documents on first run)
    qa_system.setup_system()
    
    # Interactive QA loop
    print("Document QA System Ready! Type 'quit' to exit.")
    
    while True:
        question = input("\nAsk a question about your documents: ")
        
        if question.lower() == 'quit':
            break
        
        try:
            result = qa_system.ask(question)
            
            print(f"\nAnswer: {result['answer']}")
            print(f"\nSources:")
            for i, source in enumerate(result['sources'], 1):
                print(f"  {i}. {source['source']} (Page: {source['page']})")
                print(f"     Preview: {source['content']}")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()

