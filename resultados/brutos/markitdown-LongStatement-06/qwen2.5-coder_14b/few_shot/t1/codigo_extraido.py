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
    if block:
        latex_content = f"$${latex_content}$$"
    else:
        latex_content = f"${latex_content}$"
    
    t_tag = Tag(name="w:t")
    t_tag.string = latex_content
    r_tag = Tag(name="w:r")
    r_tag.append(t_tag)
    return r_tag
