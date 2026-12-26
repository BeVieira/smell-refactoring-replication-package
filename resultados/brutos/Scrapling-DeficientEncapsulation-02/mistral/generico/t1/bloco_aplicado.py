from typing import Dict, Generator, Optional, TextIO, Union
import re
from deep_diff import DeepDiff
from markdownify import markdownify
from scrapy.selector import Selector

class Convertor:
    _extension_map: Dict[str, str] = {"md": "markdown", "html": "html", "txt": "text"}

    @classmethod
    def _import_markdownify(cls):
        try:
            from markdownify import markdownify
        except (ImportError, ModuleNotFoundError) as e:
            raise ModuleNotFoundError(
                'Markdown conversion requires the "markdownify" package. Install it with: pip install "scrapling[rag]"'
            ) from e

    @classmethod
    def _strip_noise_tags(cls, page: Selector) -> Selector:
        clean_root = deepcopy(page._root)
        for element in list(clean_root.iter(*{"script", "style", "noscript", "svg"})):
            element.drop_tree()
        return Selector(root=clean_root, url=page.url)

    @classmethod
    def _sanitize_for_ai(cls, page: Selector) -> Selector:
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
        extraction_type: str = "markdown",
        css_selector: Optional[str] = None,
        main_content_only: bool = False,
    ) -> Generator[str, None, None]:
        cls._import_markdownify()

        if not page or not isinstance(page, Selector):
            raise TypeError("Input must be of type `Selector`")
        elif extraction_type not in cls._extension_map.values():
            raise ValueError(f"Unknown extraction type: {extraction_type}")
        else:
            page = cast(Selector, page.css("body").first) if main_content_only else page
            page = cls._strip_noise_tags(page)
            page = cls._sanitize_for_ai(page)

            pages = [page] if not css_selector else cast(Selectors, page.css(css_selector))
            for page in pages:
                match extraction_type:
                    case "markdown":
                        yield markdownify(page.get_all_text(strip=True))
                    case "html":
                        yield page.get_all_text(strip=True)
                    case "text":
                        txt_content = page.get_all_text(
                            strip=True, ignore_tags=("script", "style", "noscript", "svg", "iframe")
                        )
                        for s in (
                            "\n",
                            "\r",
                            "\t",
                            " ",
                        ):
                            txt_content = TextHandler(re_sub(f"[{s}]+", s, txt_content))
                        yield txt_content
            yield ""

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
                page, cls._extension_map[extension], css_selector, main_content_only
            )
            content = "".join(content)
            with open(filename, "w", encoding="utf-8") as f:
                f.write(content)
