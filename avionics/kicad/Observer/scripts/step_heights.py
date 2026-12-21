#!/usr/bin/env python3
"""Per-part Z extents of a KiCad STEP assembly (needs cadquery-ocp).

Usage: python3 -I step_heights.py FILE.step
"""
import sys

from OCP.collections import Sequence_TDF_Label as LabelSeq
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

doc = TDocStd_Document(TCollection_ExtendedString("d"))
reader = STEPCAFControl_Reader()
reader.SetNameMode(True)
if reader.ReadFile(sys.argv[1]) != IFSelect_RetDone:
    sys.exit("cannot read " + sys.argv[1])
reader.Transfer(doc)
tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
results: dict = {}


def label_name(label) -> str:
    attr = TDataStd_Name()
    if label.FindAttribute(TDataStd_Name.GetID_s(), attr):
        return attr.Get().ToExtString()
    return "?"


def walk(label, loc) -> None:
    if tool.IsAssembly_s(label):
        comps = LabelSeq()
        tool.GetComponents_s(label, comps)
        for i in range(1, comps.Length() + 1):
            comp = comps.Value(i)
            ref = TDF_Label()
            if tool.GetReferredShape_s(comp, ref):
                walk(ref, loc.Multiplied(tool.GetLocation_s(comp)))
        return
    box = Bnd_Box()
    BRepBndLib.Add_s(tool.GetShape_s(label).Located(loc), box)
    lo, hi = box.CornerMin(), box.CornerMax()
    results.setdefault(label_name(label), []).append((lo.Z(), hi.Z()))


free = LabelSeq()
tool.GetFreeShapes(free)
for i in range(1, free.Length() + 1):
    walk(free.Value(i), TopLoc_Location())
for name, spans in sorted(results.items()):
    z0 = min(s[0] for s in spans)
    z1 = max(s[1] for s in spans)
    print(f"{name[:60]:60s} n={len(spans):3d} z {z0:7.2f}..{z1:7.2f}")
