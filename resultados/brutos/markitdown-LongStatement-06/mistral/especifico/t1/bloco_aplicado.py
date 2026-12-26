def _get_omath_tag_replacement(tag: Tag, block: bool = False) -> Tag:
    def _create_t_tag(latex: str) -> Tag:
        t_tag = Tag(name="w:t")
        t_tag.string = latex
        return t_tag

    def _create_r_tag(t_tag: Tag) -> Tag:
        r_tag = Tag(name="w:r")
        r_tag.append(t_tag)
        return r_tag

    t_tag = _create_t_tag(
        f"$${_convert_omath_to_latex(tag)}$$" if block else f"${_convert_omath_to_latex(tag)}$"
    )
    r_tag = _create_r_tag(t_tag)
    return r_tag
