from typing import Dict, Optional, Generator
from copy import deepcopy
from lxml.html import Selector
from markdownify import markdownify
from re import sub as re_sub
from .utils import TextHandler, extraction_types, _HIDDEN_XPATH, _is_hidden_element, _CONTROL_CHARS_PATTERN, _ZWC_PATTERN

class Convertor:
    """Utils for the extract shell command"""

    _extension_map: Dict[str, extraction_types] = {
        "md": "markdown",
        "html": "html",
        "txt": "text",
    }

    @classmethod
    def _convert_to_markdown(cls, body: TextHandler) -> str:
        """Convert HTML content to Markdown"""
        try:
            from markdownify import markdownify
        except (ImportError, ModuleNotFoundError) as e:
            raise ModuleNotFoundError(
                'Markdown conversion requires the "markdownify" package. Install it with: pip install "scrapling[rag]"'
            ) from e

        return markdownify(body)

    @classmethod
    def _strip_noise_tags(cls, page: Selector) -> Selector:
        """Return a copy of the Selector with noise tags removed."""
        clean_root = deepcopy(page._root)
        for element in list(clean_root.iter(*{"script", "style", "noscript", "svg"})):
            element.drop_tree()
        return Selector(root=clean_root, url=page.url)

    @classmethod
    def _sanitize_for_ai(cls, page: Selector) -> Selector:
        """Strip hidden content that could be used for prompt injection."""
        clean_root = deepcopy(page._root)
        for element in _HIDDEN_XPATH(clean_root):
            if _is_hidden_element(element):
                element.drop_tree()
        for element in clean_root.iter():
            if element.text:
                element.text = re_sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", re_sub(r"\u200B", "", element.text))
            if element.tail:
                element.tail = re_sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", re_sub(r"\u200B", "", element.tail))
        return Selector(root=clean_root, url=page.url, keep_comments=False)

    @classmethod
    def _extract_content(
        cls,
        page: Selector,
        extraction_type: extraction_types = "markdown",
        css_selector: Optional[str] = None,
        main_content_only: bool = False,
    ) -> Generator[str, None, None]:
        """Extract the content of a Selector"""
        if not isinstance(page, Selector):
            raise TypeError("Input must be of type `Selector`")
        if extraction_type not in cls._extension_map.values():
            raise ValueError(f"Unknown extraction type: {extraction_type}")

        if main_content_only:
            page = page.css("body").first or page
            page = cls._strip_noise_tags(page)
            page = cls._sanitize_for_ai(page)

        pages = [page] if not css_selector else page.css(css_selector)
        for page in pages:
            match extraction_type:
                case "markdown":
                    yield cls._convert_to_markdown(page.html_content)
                case "html":
                    yield page.html_content
                case "text":
                    txt_content = page.get_all_text(
                        strip=True, ignore_tags=("script", "style", "noscript", "svg", "iframe")
                    )
                    txt_content = re_sub(r"[\n\r\t ]+", " ", txt_content)
                    yield txt_content
        yield ""

    @classmethod
    def write_content_to_file(
        cls, page: Selector, filename: str, css_selector: Optional[str] = None, main_content_only: bool = False
    ) -> None:
        """Write a Selector's content to a file"""
        if not isinstance(page, Selector):
            raise TypeError("Input must be of type `Selector`")
        if not filename or not isinstance(filename, str) or not filename.strip():
            raise ValueError("Filename must be provided")
        if not filename.endswith((".md", ".html", ".txt")):
            raise ValueError("Unknown file type: filename must end with '.md', '.html', or '.txt'")

        extension = filename.split(".")[-1]
        content = cls._extract_content(
            page,
            cls._extension_map[extension],
            css_selector=css_selector,
            main_content_only=main_content_only,
        )
        text = ("\n\n" if extension == "md" else "").join(filter(None, content))
        with open(filename, "w", encoding=page.encoding if extension == "html" else "utf-8") as f:
            f.write(text)
