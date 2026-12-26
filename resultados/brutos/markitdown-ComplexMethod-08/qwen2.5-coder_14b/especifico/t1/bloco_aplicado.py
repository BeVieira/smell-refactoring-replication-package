def _fields_to_front_matter(documents: Any, model_id: Optional[str] = None) -> str:
    """
    Build a YAML front matter block from ``AnalyzeResult.documents[*].fields``.

    Returns an empty string when there are no documents or no non-empty fields.
    A single document uses a ``fields`` mapping. Multiple documents use an
    ordered ``documents`` list, each with its own ``fields`` mapping, so values
    from different documents cannot overwrite or be combined with one another.

    A single document has the following shape:

        ---
        modelId: prebuilt-invoice
        fields:
          VendorName: Contoso Ltd.
          InvoiceTotal: 1250.0
        ---
    """
    if not documents:
        return ""

    document_fields = _extract_document_fields(documents)
    if not any(document_fields):
        return ""

    payload = _build_payload(document_fields, model_id)
    body = _yaml_dump(payload)
    return f"---\n{body}\n---\n\n"

def _extract_document_fields(documents: List[Any]) -> List[dict]:
    document_fields = []
    for doc in documents:
        extracted = {}
        fields = getattr(doc, "fields", None) or {}
        for name, field in fields.items():
            value = _field_value(field)
            if value is None or value == "" or value == [] or value == {}:
                continue
            extracted[name] = value
        document_fields.append(extracted)
    return document_fields

def _build_payload(document_fields: List[dict], model_id: Optional[str] = None) -> dict:
    payload = {}
    if model_id:
        payload["modelId"] = model_id
    if len(document_fields) == 1:
        payload["fields"] = document_fields[0]
    else:
        payload["documents"] = [{"fields": fields} for fields in document_fields]
    return payload
