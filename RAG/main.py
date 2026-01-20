# import zipfile
# import os

# # Specify the path to the zip file
# zip_file_path = '/home/skillsproject/recall_agent_assessment.zip'
# # Specify the destination directory
# destination_directory = 'extracted_content'

# # Create the destination directory if it doesn't exist
# os.makedirs(destination_directory, exist_ok=True)

# # Open the zip file in read mode ('r') using a context manager
# with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
#     # Extract all files to the specified directory
#     zip_ref.extractall(destination_directory)


# print(f"All files extracted to '{destination_directory}'")

import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from pathlib import Path
# 1. Define the path to your folder
path = "/home/skillsproject/RAG/extracted_content/recall_agent_assessment/data/recalls"

# 2. Initialize the loader 
# 'glob' defines which files to pick (e.g., all .txt files)
# 'loader_cls' tells LangChain to use TextLoader for each file found
loader = DirectoryLoader(path, glob="**/*.txt", loader_cls=TextLoader)

# 3. Load the documents
docs = loader.load()

print(f"Successfully loaded {len(docs)} documents.")
# print(docs)



from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1. Set up the splitter
# chunk_size=1000 is a good starting point for recall notices.
# chunk_overlap=200 ensures that if a sentence is cut in half,
# it exists fully in the next chunk so context isn't lost.
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    add_start_index=True, # Good practice to track where in the original file text came from
)

# 2. Split your existing list of vehicle documents
# This takes your list of (for example) 10 vehicle documents
# and turns it into a list of perhaps 50 smaller chunks.
all_splits = text_splitter.split_documents(docs)

print(f"Original documents: {len(docs)}")
print(f"Total smaller chunks generated: {len(all_splits)}")

# # Let's look at the first two chunks created. 
# # They will likely both be from the first Honda vehicle, just smaller parts of it.
# print("--- Chunk 1 ---")
# print(all_splits[0].page_content)
# print("Metadata:", all_splits[0].metadata)

# print("\n--- Chunk 2 ---")
# print(all_splits[1].page_content)
# print("Metadata:", all_splits[1].metadata)


import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

# 1. Load the .env file (it populates os.environ)
load_dotenv() 

# 2. Retrieve the key from the environment
# LangChain also automatically looks for "GOOGLE_API_KEY" in the background
api_key = os.getenv("GEMINI_API_KEY")

# 3. Initialize the Google Embeddings model
# "text-embedding-004" is the industry-standard choice for Gemini-based RAG
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001", 
    google_api_key=api_key
)

# 4. Create and persist the Vector Store
vectorstore = Chroma.from_documents(
    documents=all_splits, 
    embedding=embeddings,
    persist_directory="./chroma_db" 
)

print(f"Stored {len(all_splits)} chunks in the vector database.")

from langchain_google_genai import ChatGoogleGenerativeAI

# Initialize Gemini LLM
# Temperature 0 is best for factual tasks like reading recall notices
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    temperature=0,
    google_api_key=api_key
)

# Create the retriever using MMR
retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 5,              # Number of chunks to send to the LLM
        "fetch_k": 20,       # Number of chunks to consider for diversity
        "lambda_mult": 0.5   # 0.5 is a balance between relevance (1) and diversity (0)
    }
)

from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

# 1. Define the System Prompt
system_prompt = (
    "You are an expert automotive safety assistant. Use the following pieces of "
    "retrieved context to answer the user's question about vehicle recalls. "
    "If you don't know the answer based on the context, say that you don't know. "
    "Keep the answer concise and professional.\n\n"
    "{context}"
)

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "{input}"),
    ]
)

# 2. Create the "Stuff" chain (combines chunks into the prompt)
question_answer_chain = create_stuff_documents_chain(llm, prompt)

# 3. Create the final Retrieval Chain
rag_chain = create_retrieval_chain(retriever, question_answer_chain)