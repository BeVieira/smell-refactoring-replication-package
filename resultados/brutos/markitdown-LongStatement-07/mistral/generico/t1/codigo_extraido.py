from bs4 import BeautifulSoup

def _pre_process_math(content: bytes) -> bytes:
    soup = BeautifulSoup(content, "xml")

    def _replace_equations(tag):
        if tag.name in ("oMathPara", "oMath"):
            tag.replace_with(_convert_to_latex(tag))

    def _convert_to_latex(tag):
        # Implement the conversion logic here
        pass

    _replace_equations(soup.find_all("oMathPara"))
    _replace_equations(soup.find_all("oMath"))

    return str(soup).encode()
