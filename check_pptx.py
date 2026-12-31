#!/usr/bin/env python3
"""Basic PPTX structural and text-object inventory. Standard library only."""
import argparse
import json
import posixpath
import re
import sys
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from xml.etree import ElementTree as ET

NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"

def inspect(path):
    with ZipFile(path) as z:
        bad = z.testzip()
        if bad:
            raise ValueError("Bad internal file: " + bad)
        names = set(z.namelist())
        root = ET.fromstring(z.read("ppt/presentation.xml"))
        rel = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        mapping = {x.attrib["Id"]: x.attrib["Target"] for x in rel.findall(REL_NS+"Relationship")}
        size = root.find("p:sldSz", NS)
        output = {"file":str(path), "slide_size_emu": dict(size.attrib) if size is not None else None,
                  "slides":[], "warnings":[]}
        ids = root.findall("./p:sldIdLst/p:sldId",NS)
        if not ids:
            output["warnings"].append("No slides in presentation")
        for i, item in enumerate(ids,1):
            target = mapping[item.attrib["{"+NS["r"]+"}id"]]
            name = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("ppt",target))
            if name not in names:
                raise ValueError("Missing slide: "+name)
            slide = ET.fromstring(z.read(name))
            words = [n.text or "" for n in slide.findall(".//a:t",NS)]
            visible = " ".join(x for x in words if x.strip())
            pictures = len(slide.findall(".//p:pic",NS))
            row = {"page":i,"slide_part":name,"text_characters":len(visible),"pictures":pictures,
                   "graphic_frames":len(slide.findall(".//p:graphicFrame",NS)),
                   "text_preview":visible[:160]}
            if not visible and pictures:
                output["warnings"].append(f"Page {i}: images but no slide XML text; review for editability.")
            if "\ufffd" in visible:
                output["warnings"].append(f"Page {i}: replacement character found.")
            output["slides"].append(row)
        return output

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pptx",type=Path)
    cli.add_argument("--json",type=Path,help="optional JSON report")
    args=cli.parse_args()
    try:
        result=inspect(args.pptx)
    except (BadZipFile,KeyError,ET.ParseError,ValueError,OSError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    report=json.dumps(result,ensure_ascii=False,indent=2)
    if args.json:
        args.json.write_text(report,encoding="utf-8")
    print(report)
    return 0
if __name__=="__main__":
    sys.exit(main())
