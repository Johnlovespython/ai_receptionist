from sqlalchemy import create_engine, text
from langchain_core.documents import Document

from app.config import settings


def _clean_lines(lines: list[str | None]) -> str:
    """Join non-empty lines with newlines."""
    return "\n".join(line for line in lines if line)


def _line(label: str, value, suffix: str = "") -> str | None:
    """Return 'label: value suffix' or None when the value is empty."""
    if value is None or value == "":
        return None
    return f"{label}: {value}{suffix}"


def _doc(content: str, source: str, row_id) -> Document:
    return Document(
        page_content=content,
        metadata={"source": source, "id": row_id, "lang": "ka"},
    )


def load_documents() -> list[Document]:
    engine = create_engine(settings.database_url)
    documents: list[Document] = []

    try:
        with engine.connect() as conn:
            faqs = conn.execute(text("""
                SELECT id, category, question, answer
                FROM faqs
            """)).mappings()

            for row in faqs:
                if not (row["question"] or row["answer"]):
                    continue
                doc = _doc(
                    _clean_lines([
                        _line("კითხვა", row["question"]),
                        _line("პასუხი", row["answer"]),
                    ]),
                    "faq",
                    row["id"],
                )
                doc.metadata["category"] = row["category"]
                documents.append(doc)

            policies = conn.execute(text("""
                SELECT id, title, content
                FROM clinic_policies
            """)).mappings()

            for row in policies:
                content = _clean_lines([
                    _line("წესი", row["title"]),
                    row["content"],
                ])
                if content:
                    documents.append(_doc(content, "clinic_policy", row["id"]))

            services = conn.execute(text("""
                SELECT s.id, s.name, s.description, s.preparation,
                       s.duration_minutes AS duration, s.price, s.currency,
                       s.requires_referral, d.name AS department
                FROM services s
                LEFT JOIN departments d ON s.department_id = d.id
                WHERE s.is_active
            """)).mappings()

            for row in services:
                if not row["name"]:
                    continue
                content = _clean_lines([
                    _line("სერვისი", row["name"]),
                    _line("განყოფილება", row["department"]),
                    _line("აღწერა", row["description"]),
                    _line("მომზადება", row["preparation"]),
                    _line("ხანგრძლივობა", row["duration"], " წუთი"),
                    _line("ფასი", row["price"], f" {row['currency'] or 'ლარი'}"),
                    "საჭიროებს ექიმის მიმართვას (რეფერალს)" if row["requires_referral"]
                    else "მიმართვა (რეფერალი) არ არის საჭირო",
                ])
                documents.append(_doc(content, "service", row["id"]))

            doctors = conn.execute(text("""
                SELECT doc.id,
                       doc.first_name || ' ' || doc.last_name AS name,
                       doc.title, doc.specialty, doc.years_experience,
                       doc.languages, doc.bio,
                       doc.consultation_fee AS fee,
                       d.name AS department
                FROM doctors doc
                LEFT JOIN departments d ON doc.department_id = d.id
                WHERE doc.is_active
            """)).mappings()

            for row in doctors:
                if not row["name"]:
                    continue
                langs = row["languages"]
                langs_val = ", ".join(langs) if isinstance(langs, list) else langs
                content = _clean_lines([
                    _line("ექიმი", row["name"]),
                    _line("წოდება", row["title"]),
                    _line("სპეციალობა", row["specialty"]),
                    _line("განყოფილება", row["department"]),
                    _line("გამოცდილება", row["years_experience"], " წელი"),
                    _line("ენები", langs_val),
                    _line("ბიოგრაფია", row["bio"]),
                    _line("კონსულტაციის ფასი", row["fee"], " ლარი"),
                ])
                documents.append(_doc(content, "doctor", row["id"]))

            departments = conn.execute(text("""
                SELECT id, name, description, floor
                FROM departments
            """)).mappings()

            for row in departments:
                content = _clean_lines([
                    _line("განყოფილება", row["name"]),
                    _line("აღწერა", row["description"]),
                    _line("სართული", row["floor"]),
                ])
                if content:
                    documents.append(_doc(content, "department", row["id"]))

            clinic_info = conn.execute(text("""
                SELECT id, name, address, phone, email, website,
                       opening_hours, emergency_note, parking
                FROM clinic_info
            """)).mappings()

            for row in clinic_info:
                content = _clean_lines([
                    _line("კლინიკა", row["name"]),
                    _line("მისამართი", row["address"]),
                    _line("ტელეფონი", row["phone"]),
                    _line("ელფოსტა", row["email"]),
                    _line("ვებგვერდი", row["website"]),
                    _line("სამუშაო საათები", row["opening_hours"]),
                    _line("სასწრაფო შემთხვევა", row["emergency_note"]),
                    _line("პარკინგი", row["parking"]),
                ])
                if content:
                    documents.append(_doc(content, "clinic_info", row["id"]))
    finally:
        engine.dispose()

    return documents