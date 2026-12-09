"""enhanced_xml: compare and merge xml.etree.ElementTree elements.

Repo: https://github.com/VatsalJagani/Python-enhanced_xml
"""

from __future__ import annotations

import copy
from collections.abc import Iterable
from xml.etree.ElementTree import Element

__author__ = "Vatsal Jagani"
__version__ = "1.1.0"

__all__ = ["CHECK_ALL", "CHECK_NONE", "EnhancedXMLElement", "EnhancedXMLException"]

CHECK_ALL = 1
CHECK_NONE = 0


class EnhancedXMLException(Exception):
    """Raised for elements that can't be wrapped or merged."""


def _text(element: Element) -> str:
    """Element text, with whitespace-only text (indentation) treated as empty."""
    text = element.text or ""
    return text if text.strip() else ""


def _attributes_match(a: Element, b: Element, check_attributes) -> bool:
    if isinstance(check_attributes, (list, tuple, set, frozenset)):
        return all(a.attrib.get(name) == b.attrib.get(name) for name in check_attributes)
    if check_attributes == CHECK_ALL:
        return a.attrib == b.attrib
    if check_attributes is None or check_attributes == CHECK_NONE:
        return True
    raise ValueError("check_attributes must be CHECK_ALL, CHECK_NONE or a list of attribute names")


def _elements_match(a: Element, b: Element, check_attributes=CHECK_ALL, check_text=True, check_children=False) -> bool:
    if a.tag != b.tag:
        return False
    if not _attributes_match(a, b, check_attributes):
        return False
    if check_text and _text(a) != _text(b):
        return False
    if check_children:
        children_a, children_b = list(a), list(b)
        if len(children_a) != len(children_b):
            return False
        return all(
            _elements_match(x, y, check_attributes, check_text, check_children=True)
            for x, y in zip(children_a, children_b)
        )
    return True


class EnhancedXMLElement:
    """Wraps an ``xml.etree.ElementTree.Element`` to add comparison and merging.

    - ``a.compare(b)`` or ``a == b`` compares tag, attributes and text.
    - ``a.merge(b)`` or ``a + b`` merges b's children into a.
    """

    def __init__(self, xml_element: Element):
        if not isinstance(xml_element, Element):
            raise EnhancedXMLException("xml_element should be an xml.etree.ElementTree.Element")
        self.xml_element = xml_element

    def __repr__(self) -> str:
        return f"EnhancedXMLElement({self.xml_element!r})"

    # Comparison

    def compare(self, other: EnhancedXMLElement, check_attributes=CHECK_ALL, check_text=True, check_children=False) -> bool:
        """Compare two elements.

        - check_attributes: CHECK_ALL (default), CHECK_NONE, or a list of attribute names to compare.
        - check_text: compare the element text (default True). Whitespace-only text, such as
          indentation, counts as empty.
        - check_children: also compare children, in order, recursively (default False).
        """
        return _elements_match(self.xml_element, other.xml_element, check_attributes, check_text, check_children)

    def __eq__(self, other):
        if not isinstance(other, EnhancedXMLElement):
            return NotImplemented
        return self.compare(other)

    __hash__ = None  # mutable wrapper: equal objects can't promise equal hashes

    # Merging

    def merge(self, other: EnhancedXMLElement) -> EnhancedXMLElement:
        """Merge other's children into this element, in place, and return self.

        Children that match (same tag, attributes and text) are merged recursively;
        the others are appended as copies, so ``other`` is never changed or shared.
        """
        if not isinstance(other, EnhancedXMLElement):
            raise EnhancedXMLException("can only merge another EnhancedXMLElement")
        if self.xml_element.tag != other.xml_element.tag:
            raise EnhancedXMLException("The root tag should be the same to merge the xml.")
        self._merge_children(self.xml_element, other.xml_element)
        return self

    def __add__(self, other: EnhancedXMLElement) -> EnhancedXMLElement:
        return self.merge(other)

    @staticmethod
    def _find_match(element: Element, candidates: Iterable[Element]) -> Element | None:
        for candidate in candidates:
            if _elements_match(candidate, element):
                return candidate
        return None

    def _merge_children(self, target: Element, source: Element) -> None:
        for child in list(source):
            match = self._find_match(child, list(target))
            if match is None:
                target.append(copy.deepcopy(child))
            else:
                self._merge_children(match, child)
