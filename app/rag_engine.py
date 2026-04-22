import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

class RAGEngine:
    def __init__(self, index_name="intelligent-knowledge-assistant"):
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", output_dimensionality=768)
        self.llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0)
        self.index_name = index_name
        self.vectorstore = None
        self.bm25_retriever = None
        self.ensemble_retriever = None

    def ingest_pdf(self, file_path: str):
        """Ingests a PDF, splits it, and adds it to the vector store and BM25 retriever."""
        loader = PyMuPDFLoader(file_path)
        documents = loader.load()
        
        # Add metadata filtering (source page is already in PyMuPDFLoader metadata)
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(documents)
        
        # Initialize Pinecone
        self.vectorstore = PineconeVectorStore.from_documents(
            chunks, 
            self.embeddings, 
            index_name=self.index_name
        )
        
        # Initialize BM25
        self.bm25_retriever = BM25Retriever.from_documents(chunks)
        self.bm25_retriever.k = 2
        
        # Initialize Ensemble (Hybrid) Search
        self.ensemble_retriever = EnsembleRetriever(
            retrievers=[self.vectorstore.as_retriever(search_kwargs={"k": 2}), self.bm25_retriever],
            weights=[0.5, 0.5]
        )
        
        return len(chunks)

    def get_answer(self, query: str):
        """Retrieves context and generates a grounded answer with self-correction."""
        if not self.ensemble_retriever:
            return {"error": "No documents ingested yet."}

        # 1. Retrieval
        docs = self.ensemble_retriever.invoke(query)
        context = "\n\n".join([f"[Page {d.metadata.get('page', 'N/A')}]: {d.page_content}" for d in docs])

        # 2. Initial Generation
        prompt = ChatPromptTemplate.from_template("""
        You are a highly accurate Knowledge Assistant. Answer the question based ONLY on the provided context.
        If you cannot find the answer in the context, say "I don't have enough information in the provided context."
        
        Context:
        {context}
        
        Question: {question}
        
        Answer:
        """)
        
        chain = prompt | self.llm | StrOutputParser()
        initial_answer = chain.invoke({"context": context, "question": query})

        # 3. Self-Correction Loop (Hallucination Detection)
        verification_prompt = ChatPromptTemplate.from_template("""
        Review the following Answer based on the Context. 
        Determine if the Answer is strictly grounded in the Context and does not include any external information.
        
        Context:
        {context}
        
        Answer:
        {answer}
        
        If the answer is grounded, respond with "GROUNDED". 
        If the answer contains hallucinations or external info, respond with "NOT GROUNDED" followed by a corrected version.
        """)
        
        verification_chain = verification_prompt | self.llm | StrOutputParser()
        verification_result = verification_chain.invoke({"context": context, "answer": initial_answer})

        final_answer = initial_answer
        hallucination_flag = False
        
        if "NOT GROUNDED" in verification_result:
            hallucination_flag = True
            final_answer = verification_result.replace("NOT GROUNDED", "").strip()

        return {
            "answer": final_answer,
            "hallucination_detected": hallucination_flag,
            "sources": [{"page": d.metadata.get("page"), "content": d.page_content} for d in docs]
        }
