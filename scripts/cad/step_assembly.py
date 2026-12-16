"""Reader for assembly STEP files with the names and colours of the parts.

Used by the checks and pictures of the centre shaft support (generate_shaft_support.py) and of the battery tray
(generate_battery_tray.py): both read cad/assembly/speedrun_chassis_T410R.step.
"""
import cadquery as cq


def read_assembly(path):
    """Parts of an assembly STEP file: list of (name, shape, colour as linear RGB or None)."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
    from OCP.TDF import TDF_Label, TDF_LabelSequence
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.Quantity import Quantity_Color
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.SetColorMode(True)
    reader.ReadFile(path)
    reader.Transfer(doc)
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ctool = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    kinds = (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen)
    labels = TDF_LabelSequence()
    tool.GetFreeShapes(labels)
    out = []

    def colour(lab, shape):
        col = Quantity_Color()
        ref = TDF_Label()
        targets = [lab] + ([ref] if tool.GetReferredShape_s(lab, ref) else [])
        for t in targets:
            for ct in kinds:
                if ctool.GetColor_s(t, ct, col):
                    return col.Red(), col.Green(), col.Blue()
        for ct in kinds:
            if ctool.GetColor(shape, ct, col):
                return col.Red(), col.Green(), col.Blue()
        return None

    def walk(lab):
        if tool.IsAssembly_s(lab):
            comps = TDF_LabelSequence()
            tool.GetComponents_s(lab, comps)
            for i in range(1, comps.Length() + 1):
                walk(comps.Value(i))
            return
        name = TDataStd_Name()
        nm = name.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), name) else ""
        shape = tool.GetShape_s(lab)
        out.append((nm, cq.Shape.cast(shape), colour(lab, shape)))
    for i in range(1, labels.Length() + 1):
        walk(labels.Value(i))
    return out
