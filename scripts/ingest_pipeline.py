"""
One-shot RAG ingestion pipeline:
Downloads/reads data from USDA, WHO, NIH, IFCT sources,
chunks the text, generates embeddings, and upserts into Milvus.

Usage:
    python -m scripts.ingest_pipeline [--source all|usda|who|nih|ifct]
"""
import argparse
import json
import re
import uuid
import os
import sys
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.watsonx_client import embed
from backend.services.milvus_client import insert_chunks, get_or_create_collection
from backend.config import get_settings

settings = get_settings()

CHUNK_SIZE = 512      # tokens (approximate via word count)
CHUNK_OVERLAP = 64

DATA_DIR = Path("data")


# ── Chunking ──────────────────────────────────────────────────────────────────
def chunk_text(text: str, source: str, category: str, disease_tag: str = "", doc_id: str = "") -> list[dict]:
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + CHUNK_SIZE
        chunk_words = words[start:end]
        chunk_text_str = " ".join(chunk_words)
        if len(chunk_text_str.strip()) < 50:
            start += CHUNK_SIZE - CHUNK_OVERLAP
            continue
        chunks.append({
            "doc_id":      doc_id or str(uuid.uuid4())[:8],
            "source":      source,
            "category":    category,
            "disease_tag": disease_tag,
            "text":        chunk_text_str,
            "embedding":   [],  # filled after batch embedding
        })
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


# ── Batch embed & insert ──────────────────────────────────────────────────────
def embed_and_insert(chunks: list[dict], batch_size: int = 32) -> int:
    total = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        texts = [c["text"] for c in batch]
        vectors = embed(texts)
        for c, v in zip(batch, vectors):
            c["embedding"] = v
        insert_chunks(batch)
        total += len(batch)
        print(f"  Inserted {total}/{len(chunks)} chunks...")
    return total


# ── USDA FoodData Central ─────────────────────────────────────────────────────
def ingest_usda():
    print("Ingesting USDA FoodData Central...")
    usda_file = DATA_DIR / "usda" / "foundation_foods.json"
    if not usda_file.exists():
        print("  Fetching USDA sample data via API...")
        url = "https://api.nal.usda.gov/fdc/v1/foods/list?dataType=Foundation&pageSize=200&api_key=DEMO_KEY"
        resp = requests.get(url, timeout=30)
        usda_file.parent.mkdir(parents=True, exist_ok=True)
        usda_file.write_text(json.dumps(resp.json(), indent=2))

    with open(usda_file) as f:
        foods = json.load(f)

    all_chunks = []
    for food in foods:
        nutrients = food.get("foodNutrients", [])
        nut_lines = [
            f"{n.get('name','')}: {n.get('amount',0)} {n.get('unitName','')}"
            for n in nutrients[:20]
        ]
        text = (
            f"Food: {food.get('description', 'Unknown')}\n"
            f"Category: {food.get('foodCategory', '')}\n"
            f"Nutrients per 100g:\n" + "\n".join(nut_lines)
        )
        doc_id = f"usda_{food.get('fdcId', uuid.uuid4().hex[:8])}"
        all_chunks.extend(chunk_text(text, "USDA", food.get("foodCategory", "General"), doc_id=doc_id))

    n = embed_and_insert(all_chunks)
    print(f"  USDA: {n} chunks inserted.")


# ── WHO Guidelines ────────────────────────────────────────────────────────────
def ingest_who():
    print("Ingesting WHO Nutrition Guidelines...")
    who_dir = DATA_DIR / "who"
    who_dir.mkdir(parents=True, exist_ok=True)

    # WHO nutrition guidelines text (curated summaries since PDFs require parsing)
    guidelines = [
        {
            "title": "WHO Healthy Diet Fact Sheet 2020",
            "disease_tag": "general diabetes hypertension obesity",
            "text": """A healthy diet helps to protect against malnutrition in all its forms.
Adults should eat at least 400g of fruits and vegetables per day.
Free sugars should be less than 10% of total energy intake (ideally below 5%).
Fat intake: total fat not more than 30% of total energy. Saturated fats below 10%.
Trans fats: less than 1% of total energy. Replace with unsaturated fats.
Salt intake: less than 5g per day reduces risk of cardiovascular disease.
Whole grains, legumes, nuts and fruits reduce chronic disease risk.
Limit processed foods, red meat, and sugar-sweetened beverages.
For diabetes management: low glycemic index foods, high fiber, portion control.
For hypertension: DASH diet, reduce sodium, increase potassium from fruits/vegetables.""",
        },
        {
            "title": "WHO Micronutrient Guidelines",
            "disease_tag": "anaemia deficiency",
            "text": """Iron: Men 8mg/day, Women 18mg/day (50mg for pregnancy). Sources: red meat, lentils, spinach.
Calcium: Adults 1000mg/day, Over 50: 1200mg/day. Sources: dairy, fortified foods, tofu.
Vitamin D: 15 micrograms (600 IU) for adults. Sources: sunlight, fatty fish, fortified milk.
Vitamin B12: 2.4 micrograms/day. Sources: meat, fish, dairy (critical for vegans/vegetarians).
Folate: 400 micrograms/day. Sources: leafy greens, legumes, fortified cereals.
Zinc: Men 11mg/day, Women 8mg/day. Sources: meat, shellfish, nuts, seeds.
Iodine: 150 micrograms/day. Sources: iodized salt, seafood, dairy.
Iron deficiency anaemia: increase iron-rich foods, pair with vitamin C for absorption.""",
        },
    ]

    all_chunks = []
    for g in guidelines:
        doc_id = f"who_{g['title'][:20].replace(' ', '_')}"
        all_chunks.extend(
            chunk_text(g["text"], "WHO", "Dietary Guidelines", g["disease_tag"], doc_id)
        )

    n = embed_and_insert(all_chunks)
    print(f"  WHO: {n} chunks inserted.")


# ── NIH Dietary Supplements ───────────────────────────────────────────────────
def ingest_nih():
    print("Ingesting NIH Dietary Supplement facts...")
    nih_dir = DATA_DIR / "nih"
    nih_dir.mkdir(parents=True, exist_ok=True)

    supplements = [
        {"name": "Vitamin D", "tag": "deficiency bone",
         "text": "Vitamin D is essential for calcium absorption and bone health. RDA: 600 IU (adults), 800 IU (>70yrs). Deficiency: rickets, osteoporosis. Sources: sunlight, fatty fish, fortified foods. Upper limit: 4000 IU/day. High-risk groups: dark skin, limited sun, elderly, obesity."},
        {"name": "Omega-3", "tag": "heart cardiovascular",
         "text": "Omega-3 fatty acids (EPA, DHA) reduce cardiovascular disease risk. RDA: 1.1-1.6g ALA/day. Sources: fatty fish (salmon, mackerel), flaxseeds, walnuts. Benefits: reduce triglycerides, lower blood pressure, anti-inflammatory. Recommended 2 servings fatty fish/week."},
        {"name": "Iron", "tag": "anaemia deficiency",
         "text": "Iron is critical for hemoglobin synthesis. Deficiency causes anaemia: fatigue, weakness. RDA: Men 8mg, Women 18mg, Pregnancy 27mg. Heme iron (meat) absorbs better than non-heme (plant). Vitamin C enhances non-heme absorption. Avoid tea/coffee with iron-rich meals."},
        {"name": "Probiotics", "tag": "gut ibs",
         "text": "Probiotics (Lactobacillus, Bifidobacterium) improve gut health and IBS symptoms. Sources: yogurt, kefir, fermented foods (kimchi, sauerkraut). Benefits: immune support, reduce antibiotic-associated diarrhea, IBS symptom relief. Recommended: 1-10 billion CFU/day."},
    ]

    all_chunks = []
    for s in supplements:
        doc_id = f"nih_{s['name'].replace(' ', '_')}"
        all_chunks.extend(chunk_text(s["text"], "NIH", "Supplements", s["tag"], doc_id))

    n = embed_and_insert(all_chunks)
    print(f"  NIH: {n} chunks inserted.")


# ── IFCT Indian Foods ─────────────────────────────────────────────────────────
def ingest_ifct():
    print("Ingesting IFCT Indian Food Composition data...")
    ifct_dir = DATA_DIR / "ifct"
    ifct_dir.mkdir(parents=True, exist_ok=True)

    indian_foods = [
        {"name": "Dal (Red Lentils, cooked)", "cat": "Legumes",
         "text": "Dal (masoor dal, cooked, per 100g): Calories 116kcal, Protein 9g, Carbs 20g, Fat 0.4g, Fiber 8g, Iron 3.3mg, Folate 181mcg. Excellent plant protein source. Recommended for vegetarian/vegan diets. Low glycemic index. Good for diabetes management."},
        {"name": "Roti (Whole Wheat Chapati)", "cat": "Cereals",
         "text": "Roti (whole wheat, per piece ~30g): Calories 71kcal, Protein 2.7g, Carbs 14g, Fat 0.5g, Fiber 2.1g. Preferred over white bread/maida for diabetes. Source of B vitamins. Whole wheat roti has GI ~62, lower than rice."},
        {"name": "Rice (Cooked, White)", "cat": "Cereals",
         "text": "Rice (cooked white, per 100g): Calories 130kcal, Protein 2.7g, Carbs 28g, Fat 0.3g, Fiber 0.4g. High glycemic index (64-72). For diabetes: prefer brown rice (GI ~55) or control portions. Parboiled rice retains more nutrients."},
        {"name": "Paneer (Cottage Cheese)", "cat": "Dairy",
         "text": "Paneer (per 100g): Calories 265kcal, Protein 18g, Carbs 3g, Fat 20g, Calcium 480mg. Excellent protein source for vegetarians. High calcium for bone health. Limit in high cholesterol/heart disease. Low carb, suitable for diabetes in moderation."},
        {"name": "Idli (Steamed Rice Cake)", "cat": "Cereals",
         "text": "Idli (one piece ~30g): Calories 39kcal, Protein 1.7g, Carbs 8g, Fat 0.2g. Fermented food: good for gut health. Low fat, low calorie. Probiotic benefits from fermentation. Suitable for weight loss and diabetes when consumed with sambar/chutney."},
    ]

    all_chunks = []
    for f in indian_foods:
        doc_id = f"ifct_{f['name'][:20].replace(' ', '_')}"
        all_chunks.extend(chunk_text(f["text"], "IFCT", f["cat"], "", doc_id))

    n = embed_and_insert(all_chunks)
    print(f"  IFCT: {n} chunks inserted.")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="all", choices=["all", "usda", "who", "nih", "ifct"])
    args = parser.parse_args()

    get_or_create_collection()

    if args.source in ("all", "usda"):  ingest_usda()
    if args.source in ("all", "who"):   ingest_who()
    if args.source in ("all", "nih"):   ingest_nih()
    if args.source in ("all", "ifct"):  ingest_ifct()

    print("\n✅ Ingestion complete.")
