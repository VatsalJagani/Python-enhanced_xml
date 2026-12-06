import copy
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from enhanced_xml import CHECK_ALL, CHECK_NONE, EnhancedXMLElement, EnhancedXMLException

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


def wrap(xml: str) -> EnhancedXMLElement:
    return EnhancedXMLElement(ET.fromstring(xml))


def canonical(element: ET.Element) -> str:
    element = copy.deepcopy(element)
    ET.indent(element, space="  ")
    return ET.canonicalize(ET.tostring(element, encoding="unicode"), strip_text=True)


# Construction

def test_rejects_non_elements():
    with pytest.raises(EnhancedXMLException):
        EnhancedXMLElement("<nav/>")


def test_accepts_element_subclasses():
    class MyElement(ET.Element):
        pass

    assert EnhancedXMLElement(MyElement("nav")).xml_element.tag == "nav"


# Comparison

def test_compare_tag_and_text():
    assert wrap("<a>x</a>").compare(wrap("<a>x</a>"))
    assert not wrap("<a>x</a>").compare(wrap("<b>x</b>"))
    assert not wrap("<a>x</a>").compare(wrap("<a>y</a>"))
    assert wrap("<a>x</a>").compare(wrap("<a>y</a>"), check_text=False)


def test_indentation_is_not_text():
    assert wrap("<a>\n  <b/>\n</a>").compare(wrap("<a><b/></a>"))


def test_check_all_attributes_is_symmetric():
    small, big = wrap('<v name="x"/>'), wrap('<v name="x" extra="1"/>')
    assert not small.compare(big)
    assert not big.compare(small)


def test_check_none_and_attribute_list():
    a, b = wrap('<v name="x" id="1"/>'), wrap('<v name="x" id="2"/>')
    assert not a.compare(b, check_attributes=CHECK_ALL)
    assert a.compare(b, check_attributes=CHECK_NONE)
    assert a.compare(b, check_attributes=["name"])
    assert not a.compare(b, check_attributes=["name", "id"])
    assert not wrap("<v/>").compare(wrap('<v name="x"/>'), check_attributes=["name"])


def test_bad_check_attributes_value():
    with pytest.raises(ValueError):
        wrap("<v/>").compare(wrap("<v/>"), check_attributes="all")


def test_check_children():
    a = wrap('<n><c label="1"/><c label="2"/></n>')
    assert a.compare(wrap('<n><c label="1"/><c label="2"/></n>'), check_children=True)
    assert not a.compare(wrap('<n><c label="1"/></n>'), check_children=True)
    assert not a.compare(wrap('<n><c label="2"/><c label="1"/></n>'), check_children=True)
    assert a.compare(wrap('<n><c label="1"/></n>'))  # children ignored by default


def test_eq_operator():
    assert wrap("<a/>") == wrap("<a/>")
    assert wrap("<a/>") != wrap("<b/>")
    assert wrap("<a/>") != "<a/>"


def test_not_hashable():
    with pytest.raises(TypeError):
        hash(wrap("<a/>"))


# Merging

def test_merge_example_files():
    a = EnhancedXMLElement(ET.parse(EXAMPLES / "a.xml").getroot())
    b = EnhancedXMLElement(ET.parse(EXAMPLES / "b.xml").getroot())
    result = a + b
    assert result is a
    expected = ET.parse(ROOT / "tests" / "data" / "expected_c.xml").getroot()
    assert canonical(a.xml_element) == canonical(expected)


def test_merge_does_not_change_or_share_other():
    a = wrap("<n><x/></n>")
    b = wrap('<n><y id="1"><z/></y></n>')
    before = ET.tostring(b.xml_element)
    a.merge(b)
    assert ET.tostring(b.xml_element) == before
    a.xml_element.find("y").set("id", "changed")
    assert b.xml_element.find("y").get("id") == "1"


def test_merge_is_idempotent():
    a = wrap('<n><c label="A"><v name="1"/></c></n>')
    b = wrap('<n><c label="A"><v name="2"/></c></n>')
    a.merge(b)
    once = canonical(a.xml_element)
    a.merge(b)
    assert canonical(a.xml_element) == once
    assert len(a.xml_element.findall("c")) == 1
    assert len(a.xml_element.findall("c/v")) == 2


def test_merge_roots_with_different_attributes():
    a = wrap('<n version="1"><x/></n>')
    a.merge(wrap('<n version="2"><y/></n>'))
    assert [child.tag for child in a.xml_element] == ["x", "y"]
    assert a.xml_element.get("version") == "1"


def test_merge_rejects_different_root_tags():
    with pytest.raises(EnhancedXMLException):
        wrap("<a/>").merge(wrap("<b/>"))


def test_merge_rejects_non_wrapped():
    with pytest.raises(EnhancedXMLException):
        wrap("<a/>").merge(ET.fromstring("<a/>"))


# Example script

def test_example_script(tmp_path):
    for name in ("a.xml", "b.xml", "merge_example.py"):
        (tmp_path / name).write_bytes((EXAMPLES / name).read_bytes())
    result = subprocess.run(
        [sys.executable, str(tmp_path / "merge_example.py")],
        capture_output=True, text=True, check=True,
        env={"PYTHONPATH": str(ROOT)},
    )
    assert result.stdout.split() == ["True", "True"]
    expected = ET.parse(ROOT / "tests" / "data" / "expected_c.xml").getroot()
    assert canonical(ET.parse(tmp_path / "c.xml").getroot()) == canonical(expected)
