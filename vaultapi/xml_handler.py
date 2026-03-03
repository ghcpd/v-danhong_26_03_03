"""XML import / export helpers for VaultAPI documents."""

from xml.etree.ElementTree import Element, SubElement, tostring

import defusedxml.ElementTree as DefusedET


def parse_xml_document(xml_string):
    """Parse an XML string and return a nested dictionary representation."""
    root = DefusedET.fromstring(xml_string)
    return _element_to_dict(root)


def _element_to_dict(element):
    return {
        "tag": element.tag,
        "attributes": dict(element.attrib),
        "text": element.text,
        "children": [_element_to_dict(child) for child in element],
    }


def parse_xml_metadata(xml_string):
    """Extract top-level tag names and their text from *xml_string*."""
    root = DefusedET.fromstring(xml_string)
    metadata = {}
    for child in root:
        if child.text:
            metadata[child.tag] = child.text
    return metadata


def export_to_xml(data, root_tag="document"):
    """Convert a flat dictionary to an XML string."""
    root = Element(root_tag)
    for key, value in data.items():
        child = SubElement(root, str(key))
        child.text = str(value)
    return tostring(root, encoding="unicode")
