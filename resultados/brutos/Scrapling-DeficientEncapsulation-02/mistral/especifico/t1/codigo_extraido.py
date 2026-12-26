class Convertor:
    _extension_map = {
        "md": "markdown",
        "html": "html",
        "txt": "text",
    }

    @classmethod
    def _get_selector(cls, page, css_selector=None, main_content_only=False):
        if not page or not isinstance(page, Selector):
            raise TypeError("Input must be of type `Selector`")

        if main_content_only:
            page = cast(Selector, page.css("body").first) or page
            page = cls._strip_noise_tags(page)
            page = cls._sanitize_for_ai(page)

        return Selector(root=page._root, url=page.url, keep_comments=False) if css_selector is None else cast(Selectors, page.css(css_selector))

    @classmethod
    def _convert(cls, selector, extraction_type):
        if not extraction_type or extraction_type not in cls._extension_map.values():
            raise ValueError(f"Unknown extraction type: {extraction_type}")

        match extraction_type:
            case "markdown":
                return cls._convert_to_markdown(selector.html_content)
            case "html":
                return selector.html_content
            case "text":
                txt_content = selector.get_all_text(
                    strip=True, ignore_tags=("script", "style", "noscript", "svg", "iframe")
                )
                for s in (
                    "\n",
                    "\r",
                    "\t",
                    " ",
                ):
                    # Remove consecutive white-spaces
                    txt_content = TextHandler(re_sub(f"[{s}]+", s, txt_content))
                return txt_content

    @classmethod
    def _install_markdownify(cls):
        try:
            from markdownify import markdownify
        except (ImportError, ModuleNotFoundError) as e:
            raise ModuleNotFoundError(
                'Markdown conversion requires the "markdownify" package. Install it with: pip install "scrapling[rag]"'
            ) from e

    @classmethod
    def _convert_to_markdown(cls, body: TextHandler) -> str:
        cls._install_markdownify()
        return markdownify(body)

    @classmethod
    def _strip_noise_tags(cls, page: Selector) -> Selector:
        """Return a copy of the Selector with noise tags removed."""
        clean_root = deepcopy(page._root)
        # Collect first: dropping a match mid-walk sends the iterator into the detached subtree, where it ends
        for element in list(clean_root.iter(*{"script", "style", "noscript", "svg"})):
            element.drop_tree()
        return Selector(root=clean_root, url=page.url)

    @classmethod
    def _sanitize_for_ai(cls, page: Selector) -> Selector:
        """Strip hidden content that could be used for prompt injection.

        Removes CSS-hidden elements, hidden slots, aria-hidden elements, <template> tags,
        HTML comments, zero-width Unicode characters, and XML-incompatible
        control characters.
        """
        clean_root = deepcopy(page._root)
        for element in cast(list, _HIDDEN_XPATH(clean_root)):
            if _is_hidden_element(element):
                element.drop_tree()
        for element in clean_root.iter():
            if element.text:
                element.text = _CONTROL_CHARS_PATTERN.sub("", _ZWC_PATTERN.sub("", element.text))
            if element.tail:
                element.tail = _CONTROL_CHARS_PATTERN.sub("", _ZWC_PATTERN.sub("", element.tail))
        return Selector(root=clean_root, url=page.url, keep_comments=False)

    @classmethod
    def _extract_content(
        cls,
        page: Selector,
        extraction_type: extraction_types = "markdown",
        css_selector: Optional[str] = None,
        main_content_only: bool = False,
    ) -> Generator[str, None, None]:
        selector = cls._get_selector(page, css_selector, main_content_only)
        for page in selector:
            yield cls._convert(page, extraction_type)

    @classmethod
    def write_content_to_file(
        cls, page: Selector, filename: str, css_selector: Optional[str] = None, main_content_only: bool = False
    ) -> None:
        if not filename or not isinstance(filename, str) or not filename.strip():
            raise ValueError("Filename must be provided")
        elif not filename.endswith((".md", ".html", ".txt")):
            raise ValueError("Unknown file type: filename must end with '.md', '.html', or '.txt'")
        else:
            extension = filename.split(".")[-1]
            content = cls._extract_content(
                page,
                cls._extension_map[extension],
                css_selector=css_selector,
                main_content_only=main_content_only,
            )
            # Build the whole text before opening the file so a failure can't leave an empty file behind
            text = ("\n\n" if extension == "md" else "").join(filter(None, content))
            # Markdown and text are produced by the converter, so they don't depend on the page charset
            with open(filename, "w", encoding=page.encoding if extension == "html" else "utf-8") as f:
                f.write(text)
