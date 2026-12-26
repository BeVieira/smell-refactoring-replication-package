from functools import partial

def _get_omath_tag_replacement(tag: Tag, block: bool = False) -> Tag:
    _convert_omath_to_latex_wrapper = partial(_convert_omath_to_latex, block)
    t_tag = Tag(name="w:t")
    t_tag.string = f"${_convert_omath_to_latex_wrapper(tag)}$" if block else f"${_convert_omath_to_latex_wrapper(tag)}$"
    r_tag = Tag(name="w:r")
    r_tag.append(t_tag)
    return r_tag
