def _get_document_fields(doc: Any) -> dict:
    fields = getattr(doc, "fields", {})
    result = {}
    for name, field in fields.items():
        value = _field_value(field)
        if value is None or value == "" or value == [] or value == {}:
            continue
        result[name] = value
    return result

def _fields_to_front_matter(documents: List[Any], model_id: Optional[str] = None) -> str:
    document_fields = [_get_document_fields(doc) for doc in documents]
    if not document_fields:
        return ""

    payload = {}
    if model_id:
        payload["modelId"] = model_id
    if len(document_fields) == 1:
        payload["fields"] = document_fields[0]
    else:
        payload["documents"] = [{"fields": fields} for fields in document_fields]

    body = _yaml_dump(payload)
    return f"---\n{body}\n---\n\n"
