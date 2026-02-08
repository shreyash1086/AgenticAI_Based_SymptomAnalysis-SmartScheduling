from sentence_transformers import SentenceTransformer, util
import numpy as np

# Load embedding model (one-time)
model = SentenceTransformer("all-MiniLM-L6-v2")

# Define medical specialties with descriptions
SPECIALTIES = {
    "Cardiology": "heart pain chest pain palpitations shortness of breath blood pressure",
    "Neurology": "headache dizziness seizures numbness memory loss fainting",
    "Orthopedics": "bone pain joint pain fracture back pain knee pain muscle pain",
    "Gastroenterology": "stomach pain abdominal pain digestion nausea vomiting liver",
    "Pulmonology": "breathing difficulty cough asthma lung infection chest congestion",
    "Dermatology": "skin rash itching acne infection hair loss allergy",
    "ENT": "ear pain throat pain sinus infection hearing loss nose blockage",
    "General Medicine": "fever weakness fatigue infection body pain"
}

# Pre-compute embeddings for specialties
specialty_names = list(SPECIALTIES.keys())
specialty_texts = list(SPECIALTIES.values())
specialty_embeddings = model.encode(specialty_texts, convert_to_tensor=True)


def predict_specialty(symptom_text: str):
    """
    Predict medical specialty based on symptom text.
    Returns specialty name and confidence score.
    """

    if not symptom_text or not symptom_text.strip():
        return {
            "specialty": "General Medicine",
            "confidence": 0.0
        }

    # Encode input symptom
    symptom_embedding = model.encode(symptom_text, convert_to_tensor=True)

    # Compute cosine similarity
    similarities = util.cos_sim(symptom_embedding, specialty_embeddings)[0]

    # Get best match
    best_index = int(np.argmax(similarities))
    best_score = float(similarities[best_index])

    return {
        "specialty": specialty_names[best_index],
        "confidence": round(best_score, 3)
    }
