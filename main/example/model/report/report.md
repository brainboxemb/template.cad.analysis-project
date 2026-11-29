# CAD design analysis

Source: model.sc
SHA-256: 3c20774ab06c65c07a21863218268fac0113ded6a06c86264d65295808ab26d7
Engine: solidcraft-cli 0.50.0

## Feature history

| ID | Name | Type | Operation | State | Definition |
| --- | --- | --- | --- | --- | --- |
| 5 | Block solid | BoxFeature | new_body | active | captured |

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

## Native pattern evidence

No recognized native pattern evidence in the captured scope.

## Modeling hints

No hints from the currently implemented rules.

## Scope

Raw evidence is in the capture response files. Response indexes are zero-based global indexes; snapshot.json coverage.evidence_files maps each index to its file and local index. Feature details not requested are unknown. This report does not reconstruct user actions or verify geometric equivalence.
