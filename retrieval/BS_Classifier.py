import joblib
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import re
from pathlib import Path

class BalanceSheet():
    def __init__(self, pdf_name):
        pdf_directory = Path("/home/anantha/Projects/Fintech/FS_Retriever/data_annual_reports/full_annual_reports")
        self.model_BS = joblib.load("storage/financial_page_classifier.joblib")
        self.pdf_path = pdf_directory / pdf_name
        vectorstore_dir = Path("/home/anantha/Projects/Fintech/FS_Retriever/vectorstore")
        vectorstore_dir.mkdir(parents=True, exist_ok=True)
        # index_path = vectorstore_dir / f"faiss_{self.pdf_path.stem}"
        # embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        # if index_path.exists():
        #     print("Loading existing vectorstore...")
        #     self.vectorstore = FAISS.load_local(str(index_path),embeddings,allow_dangerous_deserialization=True)
        # else:
        # print("Building new vectorstore...")
        self.balance_sheet_pages = self.get_balance_sheet_pages(self.pdf_path)
        for pages in self.balance_sheet_pages:
            print(pages["page_num"])




        # chunks, metadata = self.chunk_pages(self.balance_sheet_pages)
        # vectorstore = self.build_vector_store(chunks, metadata)
        # # vectorstore.save_local(str(index_path))
        # self.vectorstore = vectorstore

    def get_relevant_documents(self, retriever_querys: list):
        self.retriever_querys = retriever_querys
        docs = self.get_retrived_documents(self.vectorstore, self.retriever_querys)
        return docs

    # Could use this as a prefilter : This has a certain set of keywords which are present in the Balance Sheet so it returns a page as true if there is a possibility of it being a BS and false otherwise.
    # -> bool is the return type hint: It indicates the function is expected to return a boolean (True or False)
    def prefilter_balance_sheet(self,text: str) -> bool:
        text = text.lower()
        keywords = [
            "consolidated balance sheet",
            "balance sheet",
            "assets",
            "liabilities",
            "equity",
            "total assets",
            "total liabilities",
            "shareholders' equity",
            "current assets",
            "non-current assets"
        ]
        score = sum(1 for kw in keywords if kw in text)
        return score >= 2

    # Once you pass a PDf path in this function it will return a list of the pdf with ith index of the list being text of page i of the document
    def load_pdf_pages(self,pdf_path):
        loader = PyPDFLoader(pdf_path)
        docs = loader.load()
        return [doc.page_content for doc in docs]

    # This passes the pdf path of your annual report which is loaded using load_pdf_pages() function and it uses a pre-filter of prefilter_balance_sheet() function and filter of ML model then returns the fitlered pages as [{},....{"page_num": page's number,"text": page's text},...]
    def get_balance_sheet_pages(self,pdf_path):
        pages = self.load_pdf_pages(pdf_path)
        filtered_pages = []
        for i, page in enumerate(pages):
            if not self.prefilter_balance_sheet(page):
                continue
            pred = self.model_BS.predict([page])[0]
            if pred == "balance_sheet":
                filtered_pages.append({
                    "page_num": i,
                    "text": page
                })
        return filtered_pages

    # This returns the chunks of text as a list with also its metadata which is now composed of only page number from where the chunk came from like chunks[i] page numeber will be in metadata[i]["page_num"]
    def chunk_pages(self,pages):
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=100,       # Each chunk will have at most ~500 characters
            chunk_overlap=20,    # Each chunk overlaps with the previous one by 100 characters like below
                                # Chunk 1: [0 -------- 500]
                                # Chunk 2:        [400 -------- 900]  
            separators=["\n\n", "\n", " ", ""] # This is the most important part — it controls how splitting happens. It tries each separator in order until it finds a good split.
            )
        # It creates a smart chunking strategy that: Splits text into pieces Tries to preserve meaning and structure Avoids cutting sentences awkwardly (as much as possible)
        # Order of splitting: "\n\n" → split by paragraphs first, "\n" → then by lines, " " → then by words, "" → last resort: split by characters

        chunks = []
        metadata = []

        for p in pages:
            page_chunks = splitter.split_text(p["text"])
            
            for chunk in page_chunks:
                chunks.append(chunk)
                metadata.append({
                    "page_num": p["page_num"]
                })

        return chunks, metadata


    def build_vector_store(self,chunks, metadata):
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        ) 
        # Converts text → vector (list of numbers) e.g: "Total Assets = 5000" → [0.12, -0.44, 0.98, ..., 0.21]

        vectorstore = FAISS.from_texts(
            chunks,
            embeddings,
            metadatas=metadata
        )
        # This is where the real magic happens. What FAISS does: Stores all chunk vectors efficiently Enables fast similarity search
        # Internally, this does 3 things: 1. Convert all chunks → vectors, 2. Store them in an index, 3. Attach metadata
        # Metadata Helps filter later (e.g., only balance sheet chunks) and also Helps explain answers
        return vectorstore





    def financial_data_score(self,text):
        lines = text.split("\n") # Creates a list where each element is a line, it separates (creates new element) whenever there is '\n' which means each element is a line
        number_count = len(re.findall(r"\d+", text))
        # 1. re.findall(...): re → Python’s regular expression (regex) module, findall() → finds all matches of a pattern in the text. It returns a list of matches.
        # 2. r"\d+" (the pattern), This is the key part: \d → matches any digit (0–9), + → means one or more digits together, r"" → raw string (so \d is interpreted correctly)
        '''
        Example:
        text = "Assets: 5000, Liabilities: 3000"
        re.findall(r"\d+", text) 
        Output: ["5000", "3000"], number_count = 2 as len(re.findall(r"\d+", text))
        '''
        long_lines = sum(1 for l in lines if len(l.strip()) > 20)
        # l.strip(): “Take string l and remove whitespace (spaces, tabs, newlines) from both ends.”
        '''
        l = "   Hello World   "
        print(l.strip())
        Output: "Hello World"
        '''
        # So it basically sums and tells how lines in the text have greater than 20 characters
        # ratio of numbers to text
        num_density = number_count / max(len(text.split()), 1)
        # num_density is fraction of (number of digits present in the text)/(length of the whole text)
        # lines that look like rows (important!)
        row_like_lines = sum(
            1 for l in lines
            if re.search(r"[A-Za-z].*\d|\d.*[A-Za-z]", l) and len(l.split()) > 3
        )

        # re.search(r"[A-Za-z].*\d|\d.*[A-Za-z]", l) Checks if line has both text AND number and Order doesn’t matter
        # l.split() Splits the line into words Checks if there are more than 3 words
        # And add 1 if above both conditions are true

        return (
            2.0 * num_density +
            1.5 * (row_like_lines / max(len(lines), 1)) +
            0.5 * long_lines
        )
        # Return with what weights you want 

    def extract_exact_line(self,results, pattern): # This searches the exact line as in pattern among results
        for doc in results:
            lines = doc.page_content.split("\n")
            for l in lines:
                clean = re.sub(r"\s+", " ", l).strip().lower()
                if re.search(pattern, clean):
                    return l.strip()
        return None



    def rerank(self,query, vectorstore, k_main=10, k_side=5):
        docs = vectorstore.similarity_search(query, k=k_main)
        
        scored = []
        
        for d in docs:
            text = d.page_content
            
            # simple semantic signal (keyword overlap)
            query_terms = query.lower().split()
            text_lower = text.lower()
            sim_score = sum(1 for t in query_terms if t in text_lower) / len(query_terms)
            
            data_score = self.financial_data_score(text)
            
            final_score = (
                1.5 * sim_score +     # increased importance
                2.0 * data_score
            )
            
            scored.append((final_score, d))
        
        scored.sort(reverse=True, key=lambda x: x[0])
        ranked_list = [d for _, d in scored]
        
        pattern = r"\b" + r"\s+".join(query.lower().split()) + r"\b"
        exact_line = self.extract_exact_line(ranked_list, pattern)
        
        if exact_line is not None:
            return [Document(page_content=exact_line)]
        else:
            return ranked_list[:k_side]
        
    
    def get_retrived_documents(self,vectorstore,querys:list):
        retrived_documents = []
        for query in querys:
            retrived_documents.append(self.rerank(query, vectorstore))
        
        return [doc for sublist in retrived_documents for doc in sublist]


    def get_or_create_vectorstore(self):
        index_path = "storage/faiss_index"

        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # ✅ Case 1: Already exists → LOAD
        if os.path.exists(index_path):
            print("Loading existing FAISS index...")
            vectorstore = FAISS.load_local(
                index_path,
                embeddings,
                allow_dangerous_deserialization=True
            )
            return vectorstore

        # ❌ Case 2: Doesn't exist → BUILD
        print("Building FAISS index from scratch...")

        self.balance_sheet_pages = self.get_balance_sheet_pages(self.pdf_path)
        chunks, metadata = self.chunk_pages(self.balance_sheet_pages)

        vectorstore = self.build_vector_store(chunks, metadata)

        # Save for future runs
        vectorstore.save_local(index_path)

        return vectorstore












