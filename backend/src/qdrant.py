from langchain_qdrant import QdrantVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader
import os

from qdrant_client import QdrantClient, models

from dotenv import load_dotenv
load_dotenv()

qdrant_api_key = os.getenv("QDRANT_API_KEY")
qdrant_url = os.getenv("QDRANT_URL")


client = QdrantClient(
    api_key=qdrant_api_key,
    url=qdrant_url
)

collection_name="websites"

def create_collection(collection_name):
    client.create_collection(
        collection_name = collection_name,
        vectors_config = models.VectorParams(
            size=1536,
            distance=models.Distance.COSINE
        )
    )
    print(f"Collection {collection_name} created successfully")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=20,
    length_function=len,
)

if not client.collection_exists(collection_name):
    create_collection(collection_name)

vector_store = QdrantVectorStore(
    client=client,
    collection_name=collection_name,
    embedding = OpenAIEmbeddings(model="text-embedding-ada-002", openai_api_key=os.getenv("OPENAI_API_KEY"))
)

def upload_website_to_collection(url):
    loader = WebBaseLoader(url)
    docs = loader.load_and_split(text_splitter)
    for doc in docs:
        doc.metadata = {"source": url}
    vector_store.add_documents(docs)
    return f"Successfully uploaded {len(docs)} documents to collection {collection_name} from {url}"

upload_website_to_collection("https://hamel.dev/blog/posts/evals/")







