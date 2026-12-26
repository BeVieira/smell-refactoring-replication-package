def classify_message_type(message) -> tuple[str, str | None]:
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

    content = extract_content_string(getattr(message, 'content', None))

    message_type = None

    if message is not None:
        if isinstance(message, HumanMessage):
            message_type = "User"
            if content and content.strip() == "Continue":
                return ("Control", content)
        elif isinstance(message, ToolMessage):
            message_type = "Data"
        elif isinstance(message, AIMessage):
            message_type = "Agent"

    if message_type is None:
        message_type = "System"

    return (message_type, content)
