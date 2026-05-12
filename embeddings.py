import streamlit as st
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from config import MODEL_NAME, BATCH_SIZE


@st.cache_resource(show_spinner=False)
def load_model():
    return SentenceTransformer(MODEL_NAME)


def compute_rankings(model, resumes, job_description):
    texts = [r["text"] for r in resumes] + [job_description]
    embeddings = model.encode(texts, show_progress_bar=False, batch_size=BATCH_SIZE)
    scores = cosine_similarity(embeddings[:-1], embeddings[-1].reshape(1, -1)).flatten()
    results = []
    for i, resume in enumerate(resumes):
        results.append({
            "Filename": resume["filename"],
            "Score": round(float(scores[i]) * 100, 2),
            "Text": resume["text"],
        })
    results.sort(key=lambda x: x["Score"], reverse=True)
    for rank, r in enumerate(results, 1):
        r["Rank"] = rank
    return results
