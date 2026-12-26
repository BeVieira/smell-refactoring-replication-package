def _pre_process_math(content: bytes) -> bytes:
    soup = BeautifulSoup(content.decode(), features="xml")

    def _replace_tag(tag):
        if tag.name in ("oMathPara", "oMath"):
            _replace_equations(tag)

    for tag in soup.find_all(recursive=True):
        _replace_tag(tag)

    return str(soup).encode()
