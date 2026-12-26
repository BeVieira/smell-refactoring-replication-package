from typing import Any, Dict, List, Optional
import yaml

def _field_value(field):
    return field if isinstance(field, (str, float, int)) else None

def _fields_to_front_matter(documents: List[Any], model_id: Optional[str] = None) -> str:
    if not documents:
        return ""

    document_fields: List[Dict[str, Any]] = []
    for doc in documents:
        fields = getattr(doc, "fields", {})
        document_fields.append({k: _field_value(v) for k, v in fields.items() if _field_value(v)})

    payload = {}
    if model_id:
        payload["modelId"] = model_id
    if len(document_fields) == 1:
        payload["fields"] = document_fields[0]
    else:
        payload["documents"] = document_fields

    return f"---\n{yaml.dump(payload)}\n---\n\n"
