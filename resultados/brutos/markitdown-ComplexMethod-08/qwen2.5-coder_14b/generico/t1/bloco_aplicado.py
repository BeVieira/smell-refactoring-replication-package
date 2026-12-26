from typing import Any, Optional, List, Dict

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

    def extract_non_empty_fields(fields: Dict) -> Dict:
        return {name: value for name, field in fields.items() if (value := _field_value(field))}

    document_fields = [extract_non_empty_fields(getattr(doc, "fields", {})) for doc in documents]

    if not any(document_fields):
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
