# enhanced_xml

[![Test](https://github.com/VatsalJagani/Python-enhanced_xml/actions/workflows/test.yml/badge.svg)](https://github.com/VatsalJagani/Python-enhanced_xml/actions/workflows/test.yml)

Compare and merge `xml.etree.ElementTree` elements. No dependencies, Python 3.9+.

```python
import xml.etree.ElementTree as ET
from enhanced_xml import EnhancedXMLElement

tree = ET.parse("a.xml")
a = EnhancedXMLElement(tree.getroot())
b = EnhancedXMLElement(ET.parse("b.xml").getroot())

a == b      # compare tag, attributes and text
a + b       # merge b's children into a (same as a.merge(b))
tree.write("c.xml")
```

See [`examples/`](examples) for a full run: `a.xml` + `b.xml` gives `c.xml`.

## Install

```bash
pip install git+https://github.com/VatsalJagani/Python-enhanced_xml
```

## Compare

```python
a.compare(b, check_attributes=CHECK_ALL, check_text=True, check_children=False)
```

| Option | Values |
| --- | --- |
| `check_attributes` | `CHECK_ALL` (default), `CHECK_NONE`, or a list of attribute names |
| `check_text` | `True` (default) or `False`. Indentation-only text counts as empty. |
| `check_children` | `False` (default) or `True` to compare children in order, recursively |

`a == b` uses the defaults.

## Merge

`a.merge(b)` (or `a + b`) needs the same root tag. For each child of `b`:

- **Matching child in `a`** (same tag, attributes and text): merged recursively.
- **No match**: a copy is appended to `a`.

`a` changes in place. `b` is never changed or shared.

## Untrusted XML

`xml.etree` is not safe against malicious XML. Parse untrusted files with
[defusedxml](https://pypi.org/project/defusedxml/) and pass the parsed element in:

```python
import defusedxml.ElementTree as SafeET
a = EnhancedXMLElement(SafeET.parse("upload.xml").getroot())
```

## Develop

```bash
pip install -e . pytest ruff
pytest
ruff check .
python examples/merge_example.py
```

## Contact

- Author: Vatsal Jagani
- Email: vatsaljagani85@gmail.com
