# End-to-End BPMN Process Redesign & Implementation Guide

![Project overview: BPMN Process Redesign](assets/project-banner.svg)

I designed this process redesign to tackle a common operational problem: client onboarding slows down when teams rely on repeated intake, unclear handoffs and unowned exceptions. The guide connects current-state analysis, root-cause diagnosis and BPMN 2.0 redesign to a practical control plan and phased rollout.

**Ownership:** Sreejith Sivakumar | Process analysis, redesign, control definition, implementation planning and benefits measurement.

## Client onboarding and compliance workflow

The modelled onboarding process is fragmented, involving Sales, Operations, Compliance and Finance. Handoffs occur through email, ownership is unclear, evidence is requested multiple times and incomplete cases wait in shared inboxes.

## Business problem

Baseline assumptions for the synthetic case:

- 9 handoffs across 4 functions
- repeated data entry into 3 trackers
- no common definition of “ready for compliance review”
- delayed exception routing
- limited visibility of case age and owner

## Root-cause summary

```mermaid
mindmap
  root((Slow onboarding))
    Process
      Duplicate handoffs
      No entry criteria
      Rework loops
    People
      Unclear owner
      Shared inbox queues
    Technology
      Separate trackers
      Manual notifications
    Governance
      No SLA thresholds
      No exception taxonomy
```

## To-Be design

```mermaid
flowchart LR
    A[Client data captured once] --> B{Required fields complete?}
    B -- No --> C[Return to relationship owner]
    C --> A
    B -- Yes --> D[Automated screening + case creation]
    D --> E{Exception?}
    E -- No --> F[Compliance review]
    E -- Yes --> G[Specialist exception queue]
    G --> F
    F --> H{Approved?}
    H -- No --> I[Remediation request]
    I --> F
    H -- Yes --> J[Finance setup]
    J --> K[Operational handover]
    K --> L[Onboarding complete]
```

## Validate the process controls

The target model returns incomplete data to intake and sends remediated evidence back to compliance. Neither exception path bypasses approval.

```bash
python -m unittest discover -s tests -v
```

These structural checks validate flow references and confirm the two correction loops. The BPMN models are non-executable and are not certified against a BPMN engine.

## Improvement hypothesis

The redesign removes duplicate intake, introduces clear entry criteria, creates one case owner and routes exceptions explicitly. A reasonable pilot would test whether median cycle time, rework rate and unowned queue time improve; projected gains in this repository are hypotheses, not claimed production results.

## Contents

- `bpmn/as-is-client-onboarding.bpmn`: BPMN 2.0 XML
- `bpmn/to-be-client-onboarding.bpmn`: BPMN 2.0 XML
- `docs/root-cause-analysis.md`: 5 Whys and cause categories
- `docs/control-plan.md`: controls, KPIs and ownership
- `docs/implementation-roadmap.md`: phased rollout plan
- `docs/measurement-plan.md`: baseline and post-change metrics

## Delivery value

- A clear process map teams can use to agree on responsibilities and handoffs.
- A redesigned intake and exception path that reduces avoidable rework.
- Defined controls and a rollout plan that connect process changes to measurable outcomes.


## Model diagram exports

The SVGs are generated directly from the non-executable BPMN models and their explicit diagram-interchange layout. [Current state](diagrams/as-is-client-onboarding.svg) · [Target state](diagrams/to-be-client-onboarding.svg). Both models have BPMN DI shapes and edge waypoints for compatible modelling tools. Reproduce exports with `python scripts/export_diagrams.py` from the repository root and validate references, node overlap, edge endpoints and reproducibility with `python -m unittest discover -s tests -v`. This is a structural, not certified execution-engine, check. Related issue #1.

![Current state BPMN export](diagrams/as-is-client-onboarding.svg)

![Target state BPMN export](diagrams/to-be-client-onboarding.svg)
