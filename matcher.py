from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer("./models/all-MiniLM-L6-v2", device="cpu")

def match_resume_to_jds(resume_text, jd_texts):
    r = model.encode(resume_text, convert_to_tensor=True)
    j = model.encode(jd_texts, convert_to_tensor=True)
    scores = util.cos_sim(r, j)[0]
    return float(scores.max())*100, int(scores.argmax())