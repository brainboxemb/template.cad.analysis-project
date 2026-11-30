# Design reconstruction context

This document describes a saved CAD state, not the original script or edit chronology.
Start with the design overview and step-by-step construction guide. The technical appendix retains exact native records for reconstruction.
Consult the target CAD API separately. Preserve editable history; verify the rebuilt geometry.
Do not invent missing dimensions, constraints, body identities or design intent.

## Recorded revision information

Designer-maintained metadata (not a measured geometry difference).

| Property | Value |
| --- | --- |
| Revision | 001-baseline |
| Recorded date | 2026-11-29 |
| Parent | None (baseline) |
| Change / purpose | Register the existing native template example as a baseline. |

## Design overview

| Property | Value |
| --- | --- |
| Bodies | 1 |
| Timeline entries | 1 |
| Sketches | 0 |
| Native parameters | 4 |

**Body: Block body**

| Measured property | Value |
| --- | --- |
| World extent X × Y × Z (mm) | 6 × 4 × 2 |
| Volume (mm³) | 48.0 |
| Closed | true |

## Feature history — construction outline

Native timeline order. Step numbers are reading order; feature IDs are native references.

| Step | Feature | State | What happens |
| --- | --- | --- | --- |
| 1 | 5 — Block solid | active | Box new body — length 6 mm, width 4 mm, height 2 mm. |

## Step-by-step construction

### Step 1 — feature 5: Block solid

Box new body — length 6 mm, width 4 mm, height 2 mm.

State: **active**.

| Property | Captured value |
| --- | --- |
| Result body names | ["Block body"] |
| Component ID | 3 |
| Corner | [0.0,0.0,0.0] |
| Height expression | 2 |
| Length | 6 |
| Operation | new_body |
| Width | 4 |

**Feature inputs — expressions and evaluated values**

| Input | Parameter | Expression | Evaluated value | Unit |
| --- | --- | --- | --- | --- |
| Length | d1 | 6 | 6.0 | mm |
| Width | d2 | 4 | 4.0 | mm |
| Height | d3 | 2 | 2.0 | mm |

## Explicit construction references

Typed references only; shared body names and adjacent operations are not proof of dependency.

| Consumer feature | Referenced feature | Native field |
| ---: | ---: | --- |

No explicit references recognized.

## Repeated design structures

Observed geometric similarities are candidates for shared parameters or patterns, not recovered design intent.

No repeated families recognized in the captured scope.


Skipped eligible operations: 0.
Measured candidate families only; no inferred intent or geometry equivalence. Axis-aligned runs only; rotations, shape reflection and arbitrary direction patterns are not recognized.

## Technical appendix

The following records preserve exact captured definitions and selectors. Read the guide above first.

### Source and coverage

Source identity and document units:

~~~json
{
  "captured_feature_ids": [
    5
  ],
  "captured_sketch_ids": [],
  "marker": 1,
  "scope": "automatic",
  "source": {
    "engine": "solidcraft",
    "name": "model.sc",
    "sha256": "3c20774ab06c65c07a21863218268fac0113ded6a06c86264d65295808ab26d7",
    "version": "solidcraft-cli 0.50.0"
  },
  "units": "mm"
}
~~~

## Parameters

Native expressions and evaluated values are distinct. Equal numbers do not establish a shared parameter.
The native uses/used_by fields are the reported expression dependencies.

Parameter records:

~~~json
[
  {"comment": "", "display_value": 10.0, "error": null, "expression": "10 mm", "favorite": false, "name": "spacing", "source": "user", "unit": "mm", "used_by": [], "uses": [], "value": 10.0},
  {"comment": "", "display_value": 6.0, "error": null, "expression": "6", "favorite": false, "feature": "Block solid", "input": "Length", "name": "d1", "source": "feature", "unit": "mm", "used_by": [], "uses": [], "value": 6.0},
  {"comment": "", "display_value": 4.0, "error": null, "expression": "4", "favorite": false, "feature": "Block solid", "input": "Width", "name": "d2", "source": "feature", "unit": "mm", "used_by": [], "uses": [], "value": 4.0},
  {"comment": "", "display_value": 2.0, "error": null, "expression": "2", "favorite": false, "feature": "Block solid", "input": "Height", "name": "d3", "source": "feature", "unit": "mm", "used_by": [], "uses": [], "value": 2.0}
]
~~~


Reported parameter cycles:

~~~json
[
]
~~~

## Ordered native feature history

Component, sketch, target and selector references retain their native meaning.
An absent detail or an omitted field is unknown. Suppressed/rolled-back entries must not be blindly executed.
A body name or geometric selector is not a proven persistent topology identity.

### Step 1 — feature 5

Native summary:

~~~json
{
  "id": 5,
  "name": "Block solid",
  "type": "BoxFeature"
}
~~~


Native feature detail (definition, inputs, state, omissions):

~~~json
{
  "definition": {
    "body_names": [
      "Block body"
    ],
    "component": 3,
    "corner": [
      0.0,
      0.0,
      0.0
    ],
    "height": "2",
    "length": "6",
    "operation": "new_body",
    "width": "4"
  },
  "error": null,
  "id": 5,
  "inputs": [
    {
      "expression": "6",
      "label": "Length",
      "param": "d1",
      "unit": "mm"
    },
    {
      "expression": "4",
      "label": "Width",
      "param": "d2",
      "unit": "mm"
    },
    {
      "expression": "2",
      "label": "Height",
      "param": "d3",
      "unit": "mm"
    }
  ],
  "name": "Block solid",
  "omitted": [],
  "rolled_back": false,
  "suppressed": false,
  "type": "box",
  "type_name": "BoxFeature",
  "warning": null
}
~~~

## Sketch reconstruction

Curve/point coordinates in the sketch plane are local 2D coordinates, not world XYZ.
Use origin + u*x_dir + v*y_dir with the corresponding plane frame.
Captured world points and world_plane are separate from component-local placement.
Keep curve IDs, endpoints, constraints, profiles and linked geometry together.

## Component ownership and placements

Native component definitions below contain local occurrence transforms in native column order.
Derived placement matrices below are row-major matrices acting on column vectors.
Do not multiply world transforms twice or interpret repeated occurrences as new definitions.

Native component records:

~~~json
[
  {"bodies": [], "children": [{"component": 1, "grounded": false, "id": 2, "name": "Module:1", "parent": 0, "transform": [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]}], "construction": [], "features": [], "id": 0, "name": "model", "occurrences": [], "parent": null, "sketches": []},
  {"bodies": [], "children": [{"component": 3, "grounded": false, "id": 4, "name": "Block:1", "parent": 1, "transform": [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]}], "construction": [], "features": [], "id": 1, "name": "Module", "occurrences": [{"component": 1, "grounded": false, "id": 2, "name": "Module:1", "parent": 0, "transform": [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]}], "parent": 0, "sketches": []},
  {"bodies": ["Block body"], "children": [], "construction": [], "features": ["Block solid"], "id": 3, "name": "Block", "occurrences": [{"component": 3, "grounded": false, "id": 4, "name": "Block:1", "parent": 1, "transform": [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]}], "parent": 1, "sketches": []}
]
~~~


Derived component/occurrence inventory:

~~~json
{
  "definitions": [
    {
      "bodies": [],
      "construction": [],
      "features": [],
      "id": 0,
      "name": "model",
      "parent": null,
      "sketches": []
    },
    {
      "bodies": [],
      "construction": [],
      "features": [],
      "id": 1,
      "name": "Module",
      "parent": 0,
      "sketches": []
    },
    {
      "bodies": [
        "Block body"
      ],
      "construction": [],
      "features": [
        "Block solid"
      ],
      "id": 3,
      "name": "Block",
      "parent": 1,
      "sketches": []
    }
  ],
  "evidence": [
    3
  ],
  "matrix_convention": "row-major, column vectors, translation in last column",
  "placements": [
    {
      "component": 1,
      "grounded": false,
      "id": 2,
      "local_matrix": [
        [
          1.0,
          0.0,
          0.0,
          0.0
        ],
        [
          0.0,
          1.0,
          0.0,
          0.0
        ],
        [
          0.0,
          0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ],
      "name": "Module:1",
      "parent": 0
    },
    {
      "component": 3,
      "grounded": false,
      "id": 4,
      "local_matrix": [
        [
          1.0,
          0.0,
          0.0,
          0.0
        ],
        [
          0.0,
          1.0,
          0.0,
          0.0
        ],
        [
          0.0,
          0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ],
      "name": "Block:1",
      "parent": 1
    }
  ],
  "schema": "assembly/0.1",
  "world_paths": [
    {
      "component": 1,
      "name": "Module:1",
      "occurrence": 2,
      "path": [
        2
      ],
      "world_matrix": [
        [
          1.0,
          0.0,
          0.0,
          0.0
        ],
        [
          0.0,
          1.0,
          0.0,
          0.0
        ],
        [
          0.0,
          0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "component": 3,
      "name": "Block:1",
      "occurrence": 4,
      "path": [
        2,
        4
      ],
      "world_matrix": [
        [
          1.0,
          0.0,
          0.0,
          0.0
        ],
        [
          0.0,
          1.0,
          0.0,
          0.0
        ],
        [
          0.0,
          0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ]
}
~~~

## Final geometry checks

These are measured final-state checks, not construction instructions or proof of equivalence.

Body measurements:

~~~json
[
  {"area_mm2": 88.0, "bbox": {"max": [6.0, 4.0, 2.0], "min": [0.0, 0.0, 0.0]}, "center_of_mass": [3.0, 2.0, 1.0], "closed": true, "edges": 12, "face_types": {"plane": 6}, "faces": 6, "kernel": {"edges": 12, "faces": 6, "shells": 1, "vertices": 8}, "measured_by": "smlib", "name": "Block body", "notes": [], "vertices": 8, "visible": true, "volume_mm3": 48.0}
]
~~~

## Observed patterns and optional suggestions

Suggestions are hypotheses for review, not instructions to change the design.
Preserve the captured design unless a redesign is explicitly requested.

Recognized native patterns:

~~~json
[
]
~~~


Modeling hints:

~~~json
[
]
~~~


Derived repeated design structure evidence (review only):

~~~json
{
  "capture_scope": "automatic",
  "confidence": "candidate",
  "coordinate_rounding_mm": 1e-06,
  "groups": [],
  "note": "Measured candidate families only; no inferred intent or geometry equivalence. Axis-aligned runs only; rotations, shape reflection and arbitrary direction patterns are not recognized.",
  "schema": "design-recognition/1",
  "skipped": [],
  "source_sha256": "3c20774ab06c65c07a21863218268fac0113ded6a06c86264d65295808ab26d7"
}
~~~

## Reconstruction limits

Only the captured fields are described. Feature-specific omissions, uncaptured operations, appearances, drawings, configurations and unsupported relations may require additional inspection.
Do not assume complete coverage of the native document, exact feature dependencies, or recovery of the original parametric source. Verify the resulting model independently.
