def _fields_to_front_matter(documents: Any, model_id: Optional[str] = None) -> str:
    if not documents:
        return ""

    document_fields = []
    for doc in documents:
        fields = getattr(doc, "fields", {})
        document_fields.append(_filtered_fields(fields))

    if not document_fields:
        return ""

    payload = {"fields": document_fields}
    if model_id:
        payload["modelId"] = model_id
    if len(document_fields) > 1:
        payload["documents"] = document_fields

    return _yaml_dump(payload) + "---" + "\n\n"

def _filtered_fields(fields: dict) -> dict:
    result = {}
    for name, field in fields.items():
        value = _field_value(field)
        if value is not None and value != "" and value != [] and value != {}:
            result[name] = value
    return result
