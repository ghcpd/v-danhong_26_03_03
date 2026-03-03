"""XML import / export helpers for VaultAPI documents."""

# defusedxml provides parsers that are safe against XXE and DOCTYPE attacks
from defusedxml.ElementTree import fromstring, tostring
from xml.etree.ElementTree import Element, SubElement


def parse_xml_document(xml_string):
    """Parse an XML string and return a nested dictionary representation."""
    # defusedxml will raise an exception if dangerous constructs such as
    # DOCTYPE or external entities are present.
    root = fromstring(xml_string)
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
    # using defusedxml's fromstring for the same security guarantees
    root = fromstring(xml_string)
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
