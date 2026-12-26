def _pre_process_math(content: bytes) -> bytes:
    soup = BeautifulSoup(content.decode(), features="xml")
    _process_tags(soup, "oMathPara")
    _process_tags(soup, "oMath")
    return str(soup).encode()

def _process_tags(soup, tag_name):
    for tag in soup.find_all(tag_name):
        _replace_equations(tag)
