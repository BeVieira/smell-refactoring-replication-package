def _get_omath_tag_replacement(tag: Tag, block: bool = False) -> Tag:
    """
    Creates a replacement tag for an OMML (Office Math Markup Language) element.

    Args:
        tag (Tag): A BeautifulSoup Tag object representing the "oMath" element.
        block (bool, optional): If True, the LaTeX will be wrapped in double dollar signs for block mode. Defaults to False.

    Returns:
        Tag: A BeautifulSoup Tag object representing the replacement element.
    """
    latex_content = _convert_omath_to_latex(tag)
    latex_wrapper = _get_latex_wrapper(block)
    t_tag = Tag(name="w:t")
    t_tag.string = _create_latex_string(latex_content, latex_wrapper)
    r_tag = Tag(name="w:r")
    r_tag.append(t_tag)
    return r_tag

def _get_latex_wrapper(block: bool) -> str:
    return "$$" if block else "$"

def _create_latex_string(latex_content: str, latex_wrapper: str) -> str:
    return f"{latex_wrapper}{latex_content}{latex_wrapper}"
