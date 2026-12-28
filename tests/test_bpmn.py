"""Structural checks for the non-executable synthetic process models."""
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

NS = '{http://www.omg.org/spec/BPMN/20100524/MODEL}'
MODELS = Path(__file__).resolve().parents[1] / 'bpmn'


def parse(filename):
    process = ET.parse(MODELS / filename).find(NS + 'process')
    assert process is not None
    elements = list(process)
    nodes = {e.attrib['id']: e for e in elements if e.tag != NS + 'sequenceFlow'}
    flows = {e.attrib['id']: e for e in elements if e.tag == NS + 'sequenceFlow'}
    return process, nodes, flows


class ProcessTests(unittest.TestCase):
    def test_both_models_have_consistent_references(self):
        for file in ('as-is-client-onboarding.bpmn','to-be-client-onboarding.bpmn'):
            with self.subTest(file=file):
                process, nodes, flows = parse(file)
                self.assertEqual(process.attrib['isExecutable'], 'false')
                for fid, flow in flows.items():
                    source = nodes[flow.attrib['sourceRef']]
                    target = nodes[flow.attrib['targetRef']]
                    self.assertIn(fid, [x.text for x in source.findall(NS + 'outgoing')])
                    self.assertIn(fid, [x.text for x in target.findall(NS + 'incoming')])
                for nid, node in nodes.items():
                    for x in node.findall(NS + 'incoming'):
                        self.assertEqual(flows[x.text].attrib['targetRef'], nid)
                    for x in node.findall(NS + 'outgoing'):
                        self.assertEqual(flows[x.text].attrib['sourceRef'], nid)

    def test_incomplete_case_returns_to_intake(self):
        _, _, flows = parse('to-be-client-onboarding.bpmn')
        self.assertEqual(flows['F5'].attrib['sourceRef'], 'Return')
        self.assertEqual(flows['F5'].attrib['targetRef'], 'Capture')

    def test_remediation_returns_to_compliance(self):
        _, nodes, flows = parse('to-be-client-onboarding.bpmn')
        self.assertEqual(flows['F13'].attrib['sourceRef'], 'Remediate')
        self.assertEqual(flows['F13'].attrib['targetRef'], 'Compliance')
        self.assertEqual([x.text for x in nodes['Finance'].findall(NS+'incoming')], ['F11'])


if __name__ == '__main__':
    unittest.main()
