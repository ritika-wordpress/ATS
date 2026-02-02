# ravendb_service.py
from ravendb import DocumentStore
from models import Candidate

RAVEN_URL = "http://127.0.0.1:8080"
DB_NAME = "Hackthon"

store = DocumentStore(urls=[RAVEN_URL], database=DB_NAME)
store.initialize()


def save_or_update_candidate(email, resume_text, best_jd_idx, resume_file):
    with store.open_session() as session:

        results = list(
            session.query(Candidate).where_equals("email", email)
        )
        candidate = results[0] if results else None

        if candidate:
            candidate.resume_text = resume_text
            candidate.best_jd_idx = int(best_jd_idx)
        else:
            candidate = Candidate(
                email=email,
                resume_text=resume_text,
                best_jd_idx=int(best_jd_idx)
            )
            session.store(candidate)

        session.save_changes()

        # ✅ CORRECT RavenDB Python way
        candidate_id = session.advanced.get_document_id(candidate)

        session.advanced.attachments.store(
            candidate_id,
            resume_file.name,
            resume_file.getvalue(),
            resume_file.type
        )

        session.save_changes()
