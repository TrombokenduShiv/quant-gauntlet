"""List files in the public Binance archive."""

import xml.etree.ElementTree as ET

import requests

LIST = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"


def list_s3(prefix, delimiter=""):
    keys, folders, marker = [], [], ""
    while True:
        params = {"prefix": prefix, "delimiter": delimiter, "marker": marker}
        response = requests.get(LIST, params=params, timeout=30)
        response.raise_for_status()
        root = ET.fromstring(response.content)
        page = [e.findtext(NS + "Key") for e in root.findall(NS + "Contents")]
        keys += page
        folders += [
            e.findtext(NS + "Prefix") for e in root.findall(NS + "CommonPrefixes")
        ]
        if root.findtext(NS + "IsTruncated") != "true":
            return keys, folders
        marker = root.findtext(NS + "NextMarker") or page[-1]
