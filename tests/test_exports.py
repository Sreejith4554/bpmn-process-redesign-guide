import hashlib
import pathlib
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
NS="{http://www.omg.org/spec/BPMN/20100524/MODEL}"
BPMNDI="{http://www.omg.org/spec/BPMN/20100524/DI}"
DI="{http://www.omg.org/spec/DD/20100524/DI}"
DC="{http://www.omg.org/spec/DD/20100524/DC}"
class ExportTests(unittest.TestCase):
    def test_interchange_and_svg_complete(self):
        for model in (ROOT/"bpmn").glob("*.bpmn"):
            tree=ET.parse(model);process=tree.find(NS+"process")
            nodes={e.attrib["id"] for e in process if e.tag!=NS+"sequenceFlow"}
            flows={e.attrib["id"] for e in process if e.tag==NS+"sequenceFlow"}
            plane=tree.find(f"{BPMNDI}BPMNDiagram/{BPMNDI}BPMNPlane")
            self.assertEqual(plane.get("bpmnElement"),process.get("id"))
            self.assertEqual({s.get("bpmnElement") for s in plane.findall(BPMNDI+"BPMNShape")},nodes)
            self.assertEqual({e.get("bpmnElement") for e in plane.findall(BPMNDI+"BPMNEdge")},flows)
            boxes={}
            for s in plane.findall(BPMNDI+"BPMNShape"):
                b=s.find(DC+"Bounds");boxes[s.get("bpmnElement")]=tuple(float(b.get(k)) for k in ("x","y","width","height"))
            for edge in plane.findall(BPMNDI+"BPMNEdge"):
                pts=[(float(p.get("x")),float(p.get("y"))) for p in edge.findall(DI+"waypoint")]
                self.assertGreaterEqual(len(pts),2)
                flow=next(f for f in process if f.get("id")==edge.get("bpmnElement"))
                for coord,ref in [(pts[0],flow.get("sourceRef")),(pts[-1],flow.get("targetRef"))]:
                    x,y,w,h=boxes[ref];a,b=coord;self.assertTrue(x<=a<=x+w and y<=b<=y+h and (a in (x,x+w) or b in (y,y+h)))
            svg=ET.parse(ROOT/"diagrams"/(model.stem+".svg"));ids={e.get("id") for e in svg.iter()}
            self.assertTrue({"node-"+x for x in nodes}|{"edge-"+x for x in flows} <= ids)
            for i,(x,y,w,h) in enumerate(boxes.values()):
                vw,vh=map(float,svg.getroot().get("viewBox").split()[2:])
                self.assertTrue(0<=x<x+w<=vw and 0<=y<y+h<=vh)
                for x2,y2,w2,h2 in list(boxes.values())[i+1:]:
                    self.assertTrue(x+w<=x2 or x2+w2<=x or y+h<=y2 or y2+h2<=y)
    def test_reproducible_export(self):
        paths=list((ROOT/"bpmn").glob("*.bpmn"))+list((ROOT/"diagrams").glob("*.svg"))
        before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        subprocess.run([sys.executable,str(ROOT/"scripts/export_diagrams.py")],check=True)
        self.assertEqual(before,{p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
if __name__=="__main__":unittest.main()
