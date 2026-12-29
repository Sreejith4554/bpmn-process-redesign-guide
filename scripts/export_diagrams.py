"""Generate diagram interchange and SVG exports from the actual process models."""
from pathlib import Path
import xml.etree.ElementTree as ET
import textwrap
import html

ROOT=Path(__file__).resolve().parents[1]
MODEL="http://www.omg.org/spec/BPMN/20100524/MODEL"
BPMNDI="http://www.omg.org/spec/BPMN/20100524/DI"
DI="http://www.omg.org/spec/DD/20100524/DI"
DC="http://www.omg.org/spec/DD/20100524/DC"
for prefix, uri in [("",MODEL),("bpmndi",BPMNDI),("di",DI),("dc",DC)]:
    ET.register_namespace(prefix,uri)
def tag(ns,name):return f"{{{ns}}}{name}"

LAYOUTS={
"as-is-client-onboarding": {
 "size":(1300,455),"title":"Current state | Client onboarding",
 "nodes":{"StartEvent_1":(48,180,48,48),"Task_Sales":(140,160,160,90),"Task_Ops":(338,160,160,90),"Task_Compliance":(536,160,160,90),"Gateway_Complete":(738,177,56,56),"Task_Rework":(745,323,190,84),"Task_Finance":(982,160,160,90),"EndEvent_1":(1200,180,48,48)},
 "flows":{"Flow_1":[(96,204),(140,204)],"Flow_2":[(300,205),(338,205)],"Flow_3":[(498,205),(536,205)],"Flow_4":[(696,205),(738,205)],"Flow_5":[(794,205),(982,205)],"Flow_6":[(766,233),(766,300),(840,300),(840,323)],"Flow_7":[(935,365),(1062,365),(1062,250)],"Flow_8":[(1142,205),(1200,205)]},
 "labels":{"Flow_5":(875,192),"Flow_6":(777,283)}
},
"to-be-client-onboarding": {
 "size":(1660,470),"title":"Target state | Controlled client onboarding",
 "nodes":{"Start":(42,180,48,48),"Capture":(132,160,158,90),"Complete":(328,177,56,56),"Return":(300,333,178,84),"Screen":(431,160,160,90),"Exception":(635,177,56,56),"Specialist":(690,333,160,84),"Compliance":(837,160,170,90),"Approved":(1043,177,56,56),"Remediate":(1010,333,172,84),"Finance":(1140,160,160,90),"Handover":(1340,160,165,90),"End":(1570,180,48,48)},
 "flows":{"F1":[(90,204),(132,204)],"F2":[(290,205),(328,205)],"F3":[(384,205),(431,205)],"F4":[(356,233),(356,309),(389,309),(389,333)],"F5":[(300,375),(211,375),(211,250)],"F6":[(591,205),(635,205)],"F7":[(691,205),(837,205)],"F8":[(663,233),(663,310),(770,310),(770,333)],"F9":[(850,375),(875,375),(875,250)],"F10":[(1007,205),(1043,205)],"F11":[(1099,205),(1140,205)],"F12":[(1071,233),(1071,308),(1096,308),(1096,333)],"F13":[(1010,375),(969,375),(969,250)],"F14":[(1300,205),(1340,205)],"F15":[(1505,205),(1570,205)]},
 "labels":{"F3":(403,192),"F4":(370,291),"F7":(753,192),"F8":(675,290),"F11":(1120,192),"F12":(1083,290)}
}}
def generate(name):
    config=LAYOUTS[name]
    file=ROOT/"bpmn"/(name+".bpmn")
    doc=ET.parse(file); root=doc.getroot(); process=root.find(tag(MODEL,"process"))
    nodes={x.attrib["id"]:x for x in process if x.tag!=tag(MODEL,"sequenceFlow")}
    flows={x.attrib["id"]:x for x in process if x.tag==tag(MODEL,"sequenceFlow")}
    assert set(nodes)==set(config["nodes"]) and set(flows)==set(config["flows"])
    for found in root.findall(tag(BPMNDI,"BPMNDiagram")):root.remove(found)
    diagram=ET.SubElement(root,tag(BPMNDI,"BPMNDiagram"),id=process.attrib["id"]+"_Diagram")
    plane=ET.SubElement(diagram,tag(BPMNDI,"BPMNPlane"),id=process.attrib["id"]+"_Plane",bpmnElement=process.attrib["id"])
    for key in nodes:
        x,y,w,h=config["nodes"][key]
        shape=ET.SubElement(plane,tag(BPMNDI,"BPMNShape"),id=key+"_di",bpmnElement=key)
        if nodes[key].tag==tag(MODEL,"exclusiveGateway"):shape.set("isMarkerVisible","true")
        ET.SubElement(shape,tag(DC,"Bounds"),x=str(x),y=str(y),width=str(w),height=str(h))
    for key in flows:
        pts=config["flows"][key]; edge=ET.SubElement(plane,tag(BPMNDI,"BPMNEdge"),id=key+"_di",bpmnElement=key)
        for x,y in pts:ET.SubElement(edge,tag(DI,"waypoint"),x=str(x),y=str(y))
        if key in config["labels"]:
            x,y=config["labels"][key]; label=ET.SubElement(edge,tag(BPMNDI,"BPMNLabel"))
            ET.SubElement(label,tag(DC,"Bounds"),x=str(x-14),y=str(y-14),width="28",height="15")
    ET.indent(root,space="  ")
    doc.write(file,encoding="utf-8",xml_declaration=True)
    esc=lambda text:html.escape(text,quote=True)
    w,h=config["size"]
    def multiline(text,x,y,max_chars=18,color="#142c46",size=14):
        lines=textwrap.wrap(text,max_chars,break_long_words=False)
        return "".join(f'<text x="{x}" y="{y+(i-(len(lines)-1)/2)*17}" text-anchor="middle" fill="{color}" font-family="Arial,sans-serif" font-size="{size}" font-weight="600">{esc(line)}</text>' for i,line in enumerate(lines))
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{esc(config["title"])}</title><desc id="desc">Non-executable synthetic process model, generated from source and diagram-interchange layout.</desc><defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L6,3 L0,6" fill="#466a90"/></marker></defs><rect width="100%" height="100%" rx="14" fill="#f3f6fa"/><rect width="100%" height="92" rx="14" fill="#10263f"/><text x="34" y="40" fill="#a2cafa" font-family="Arial,sans-serif" font-size="15" font-weight="bold">BUSINESS PROCESS DESIGN · SYNTHETIC SCENARIO</text><text x="34" y="72" fill="white" font-family="Arial,sans-serif" font-size="25" font-weight="bold">{esc(config["title"])}</text>']
    for key, flow in flows.items():
        pts=config["flows"][key]; label=flow.attrib.get("name")
        svg.append(f'<polyline id="edge-{key}" points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="#466a90" stroke-width="2.2" stroke-linejoin="round" marker-end="url(#arrow)"/>')
        if label:
            x,y=config["labels"][key];svg.append(f'<text x="{x}" y="{y}" text-anchor="middle" fill="#225c90" font-family="Arial,sans-serif" font-weight="bold" font-size="13">{esc(label)}</text>')
    for key,node in nodes.items():
        x,y,a,b=config["nodes"][key];cx=x+a/2;cy=y+b/2;n=node.attrib.get("name",key)
        svg.append(f'<g id="node-{key}">')
        if node.tag==tag(MODEL,"exclusiveGateway"):
            svg.append(f'<polygon points="{cx},{y} {x+a},{cy} {cx},{y+b} {x},{cy}" fill="#dbeaf8" stroke="#245f94" stroke-width="2.2"/><path d="M{cx-8},{cy-8}l16,16m0,-16l-16,16" stroke="#245f94" stroke-width="3"/>')
            svg.append(multiline(n,cx,y-32,21,size=13))
        elif node.tag in {tag(MODEL,"startEvent"),tag(MODEL,"endEvent")}:
            svg.append(f'<circle cx="{cx}" cy="{cy}" r="{a/2-2}" fill="#fff" stroke="#245f94" stroke-width="{4 if node.tag==tag(MODEL,"endEvent") else 2}"/>')
            svg.append(multiline(n,cx,y+b+28,16,size=12))
        else:
            svg.append(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="9" fill="#fff" stroke="#466a90" stroke-width="2"/>')
            svg.append(multiline(n,cx,cy,20))
        svg.append("</g>")
    svg.append("</svg>")
    (ROOT/"diagrams"/(name+".svg")).write_text("".join(svg)+"\n",encoding="utf-8")
if __name__=="__main__":
    for key in LAYOUTS:generate(key)
