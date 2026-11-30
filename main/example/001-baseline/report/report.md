# CAD design analysis

Source: model.sc
SHA-256: 3c20774ab06c65c07a21863218268fac0113ded6a06c86264d65295808ab26d7
Engine: solidcraft-cli 0.50.0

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


## Parameters

| Name | Expression | Value | Unit | Uses |
| --- | --- | --- | --- | --- |
| spacing | 10 mm | 10.0 | mm |  |
| d1 | 6 | 6.0 | mm |  |
| d2 | 4 | 4.0 | mm |  |
| d3 | 2 | 2.0 | mm |  |

## Bodies

| Name | Volume (mm³) | Faces |
| --- | --- | --- |
| Block body | 48.0 | 6 |

## Sketches

| ID | Name | DOF | Status |
| --- | --- | --- | --- |

## Component definitions

| ID | Name | Owned bodies |
| --- | --- | --- |
| 0 | model |  |
| 1 | Module |  |
| 3 | Block | Block body |

## Occurrence paths

| Path (IDs) | Component ID | Name | World origin (mm) |
| --- | --- | --- | --- |
| 2 | 1 | Module:1 | [0.0, 0.0, 0.0] |
| 2/4 | 3 | Block:1 | [0.0, 0.0, 0.0] |

World transforms are derived by composing the native local placement matrices; see assembly.json.

## Repeated design structures

Observed geometric similarities are candidates for shared parameters or patterns, not recovered design intent.

No repeated families recognized in the captured scope.


Skipped eligible operations: 0.
Measured candidate families only; no inferred intent or geometry equivalence. Axis-aligned runs only; rotations, shape reflection and arbitrary direction patterns are not recognized.


## Native pattern evidence

No recognized native pattern evidence in the captured scope.

## Modeling hints

No hints from the currently implemented rules.

## Scope

Raw evidence is in the capture response files. Response indexes are zero-based global indexes; snapshot.json coverage.evidence_files maps each index to its file and local index. Feature details not requested are unknown. This report does not reconstruct user actions or verify geometric equivalence.
