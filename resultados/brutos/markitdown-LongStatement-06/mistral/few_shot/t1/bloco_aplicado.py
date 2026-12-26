def _get_omath_tag_replacement(tag: Tag, block: bool = False) -> Tag:
    t_tag = Tag(name="w:t")
    t_tag_str = (
        f"$${_convert_omath_to_latex(tag)}$$"
        if block
        else f"${_convert_omath_to_latex(tag)}$"
    )
    t_tag.string = t_tag_str
    r_tag = Tag(name="w:r")
    r_tag.append(t_tag)
    return r_tag

def _wrap_latex_in_dollars(latex: str, block: bool) -> str:
    return f"$${latex}$$" if block else f"${latex}$"
