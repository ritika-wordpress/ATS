# models.py
class Candidate:
    collection = "Candidates"   # 🔥 REQUIRED by RavenDB

    def __init__(self, email, resume_text=None, best_jd_idx=None):
        self.email = email
        self.resume_text = resume_text
        self.best_jd_idx = best_jd_idx
