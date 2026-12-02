
import os
import uuid

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from groq import Groq
from dotenv import load_dotenv

from app.database import collection


# --------------------------------
# 1. Load environment variables
# --------------------------------

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing!")

groq_client = Groq(api_key=GROQ_API_KEY)


# --------------------------------
# 2. Load embedding model
# --------------------------------

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# --------------------------------
# 3. Configure text splitter
# --------------------------------

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)


# --------------------------------
# 4. Process uploaded PDF
# --------------------------------

def process_pdf(pdf_path, filename):

    reader = PdfReader(pdf_path)

    documents = []
    metadatas = []
    ids = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if not text or not text.strip():
            continue

        chunks = text_splitter.split_text(text)

        for chunk in chunks:

            chunk_id = str(uuid.uuid4())

            documents.append(chunk)

            metadatas.append({
                "filename": filename,
                "page_number": page_number
            })

            ids.append(chunk_id)

    if not documents:
        raise ValueError(
            f"No readable text found in {filename}"
        )

    # Convert chunks into embeddings

    embeddings = embedding_model.encode(
        documents,
        batch_size=32,
        show_progress_bar=False,
        normalize_embeddings=True
    ).tolist()

    # Store chunks and embeddings in ChromaDB

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(documents)


# --------------------------------
# 5. Ask question using RAG
# --------------------------------

def ask_question(question):

    if collection.count() == 0:
        raise ValueError(
            "Please upload PDFs first."
        )

    if not question or not question.strip():
        raise ValueError(
            "Please enter a question."
        )

    # Convert question into embedding

    question_embedding = embedding_model.encode(
        question,
        normalize_embeddings=True
    ).tolist()

    # Retrieve relevant chunks

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(5, collection.count()),
        include=[
            "documents",
            "distances",
            "metadatas"
        ]
    )

    retrieved_chunks = results["documents"][0]
    retrieved_metadata = results["metadatas"][0]

    if not retrieved_chunks:
        raise ValueError(
            "No relevant information found in uploaded PDFs."
        )

   
    # 6. Prepare context and sources
    # --------------------------------

    context_parts = []
    sources = []
    seen_sources = set()

    for chunk, metadata in zip(
        retrieved_chunks,
        retrieved_metadata
    ):

        filename = metadata["filename"]
        page_number = metadata["page_number"]

        # Add every retrieved chunk to context

        context_parts.append(
            f"Source: {filename}, Page: {page_number}\n{chunk}"
        )

        # Avoid duplicate source references

        source_key = (filename, page_number)

        if source_key not in seen_sources:

            sources.append({
                "filename": filename,
                "page_number": page_number
            })

            seen_sources.add(source_key)

    context = "\n\n".join(context_parts)

    # --------------------------------
    # 7. Prepare LLM prompt
    # --------------------------------

    prompt = f"""
You are an intelligent PDF question-answering assistant.

Answer the user's question using ONLY the information
available in the provided PDF context.

IMPORTANT FORMATTING INSTRUCTIONS:

1. Write answers in a clear and readable format.
2. Avoid long paragraphs.
3. Use a suitable heading for the answer.
4. Use bullet points for explanations and key information.
5. Use numbered lists when explaining steps or processes.
6. Use **bold** to highlight important terms.
7. Keep sentences short and simple.
8. If the question asks for a definition, provide a
   short definition followed by key points if necessary.
9. If the question asks for differences, use a comparison
   table when the context supports it.
10. Do not repeat the same information.
11. Do not add information from outside the PDF.
12. If the answer is not available in the context,
    clearly say that the uploaded documents do not
    contain enough information.

PDF CONTEXT:

{context}

USER QUESTION:

{question}

Provide a well-structured answer:
"""
    # --------------------------------
    # 8. Generate answer using Groq
    # --------------------------------

    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer,
        "sources": sources
    }
