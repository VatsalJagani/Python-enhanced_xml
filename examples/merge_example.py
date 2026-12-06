"""Compare and merge examples/a.xml and examples/b.xml, then write examples/c.xml.

Run from the repository root:  python examples/merge_example.py
"""

import xml.etree.ElementTree as ET
from pathlib import Path

from enhanced_xml import EnhancedXMLElement

HERE = Path(__file__).parent

tree_a = ET.parse(HERE / "a.xml")
a = EnhancedXMLElement(tree_a.getroot())
b = EnhancedXMLElement(ET.parse(HERE / "b.xml").getroot())

print(a.compare(b))  # True: same root tag, attributes and text
print(a == b)        # same as compare() with default options

a + b  # or a.merge(b): b's children are merged into a, in place

ET.indent(tree_a, space="  ")
tree_a.write(HERE / "c.xml", encoding="unicode")
