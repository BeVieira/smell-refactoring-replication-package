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
    t_tag = _create_t_tag(latex_content, block)
    r_tag = Tag(name="w:r")
    r_tag.append(t_tag)
    return r_tag

def _create_t_tag(latex_content: str, block: bool) -> Tag:
    t_tag = Tag(name="w:t")
    t_tag.string = _format_latex_content(latex_content, block)
    return t_tag

def _format_latex_content(latex_content: str, block: bool) -> str:
    return f"$${latex_content}$$" if block else f"${latex_content}$"
