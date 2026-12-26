from bs4 import BeautifulSoup

def _pre_process_math(content: bytes) -> bytes:
    """
    Pre-processes the math content in a DOCX -> XML file by converting OMML (Office Math Markup Language) elements to LaTeX.
    This preprocessed content can be directly replaced in the DOCX file -> XMLs.

    Args:
        content (bytes): The XML content of the DOCX file as bytes.

    Returns:
        bytes: The processed content with OMML elements replaced by their LaTeX equivalents, encoded as bytes.
    """

    soup = BeautifulSoup(content.decode(), features="xml")

    def _replace_equations(tag):
        # Extract equation content and convert to LaTeX
        equation_content = tag.text
        latex_equation = convert_to_latex(equation_content)
        tag.string = latex_equation

    for tag in soup.find_all(["oMathPara", "oMath"]):
        _replace_equations(tag)

    return str(soup).encode()
