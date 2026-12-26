def _fields_to_front_matter(documents: Any, model_id: Optional[str] = None) -> str:
    """
    Build a YAML front matter block from AnalyzeResult.documents[*].fields.

    Returns an empty string when there are no documents or no non-empty fields.
    """
    if not documents:
        return ""

    def _extract_fields(document):
        fields = getattr(document, "fields", None) or {}
        extracted = {}
        for name, field in fields.items():
            value = _field_value(field)
            if value is None or value == "" or value == [] or value == {}:
                continue
            extracted[name] = value
        return extracted

    document_fields = [_extract_fields(doc) for doc in documents]

    if not any(document_fields):
        return ""

    payload: dict = {}
    if model_id:
        payload["modelId"] = model_id
    if len(document_fields) == 1:
        payload["fields"] = document_fields[0]
    else:
        payload["documents"] = [{"fields": fields} for fields in document_fields]

    body = _yaml_dump(payload)
    return f"---\n{body}\n---\n\n"
