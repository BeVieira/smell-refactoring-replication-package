from typing import Any, List, Optional

def _fields_to_front_matter(documents: Any, model_id: Optional[str] = None) -> str:
    """
    Builds a YAML front matter block from AnalyzeResult.documents[*].fields.

    Returns an empty string when there are no documents or no non-empty fields.
    """

    if not documents:
        return ""

    document_fields: List[dict] = []
    for doc in documents:
        fields = getattr(doc, "fields", None) or {}
        extracted = {name: _field_value(field) for name, field in fields.items() if _field_value(field)}
        document_fields.append(extracted)

    if not any(document_fields):
        return ""

    payload: dict = {"modelId": model_id}
    if len(document_fields) == 1:
        payload["fields"] = document_fields[0]
    else:
        payload["documents"] = [{"fields": fields} for fields in document_fields]

    body = _yaml_dump(payload)
    return f"---\n{body}\n---\n\n"

