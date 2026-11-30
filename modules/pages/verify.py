"""Validate published native identity, revision metadata and rendered reports."""
import hashlib
import json
import math
from pathlib import Path
import yaml
from zipfile import ZipFile


def verify(site: Path, project: Path):
    rows = json.loads((site / "data/project.json").read_text())["analyses"]
    for row in rows:
        owner, revision = row["analysis"], row["revision"]
        data = site / "data" / owner / revision
        raw = (data / "model.sc").read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["sha256"]:
            raise ValueError(f"Native hash mismatch: {data}")
        original = project / "models" / owner / "revisions" / (revision + ".sc")
        if original.read_bytes() != raw:
            raise ValueError(f"Native source mismatch: {original}")
        if not (data / "preview.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Invalid native preview: {data}")
        html = (site / "analysis" / owner / revision / "index.html").read_text()
        register = yaml.safe_load((site / "data" / owner / "revision.yml").read_text())["revisions"]
        metadata = next(r for r in register if r["id"] == revision)
        if row["revision_metadata"] != metadata:
            raise ValueError(f"Revision metadata mismatch: {data}")
        if not all(s in html for s in ("Feature history", "Modeling hints", "Recorded revision information", "Download complete revision register")):
            raise ValueError(f"Missing report sections: {data}")
        if metadata["summary"] not in (data / "report/design-context.md").read_text():
            # The register renderer escapes Markdown table cells; use exact metadata separately.
            from html import escape
            if escape(metadata["summary"], quote=False).replace("|", "&#124;").replace("\n", " ").replace("\r", " ") not in (data / "report/design-context.md").read_text():
                raise ValueError(f"Missing design context metadata: {data}")
        if not all(s in html for s in ("Download complete analysis (.zip)", "Download analysis (.md)", "Download AI reconstruction context (.md)")):
            raise ValueError(f"Missing prominent download links: {data}")
        recognition = json.loads((data / "report/recognition.json").read_text())
        context = (data / "report/design-context.md").read_text()
        context_html = (site / "analysis" / owner / f"{revision}-context" / "index.html").read_text()
        if (recognition["schema"] != "design-recognition/1"
                or recognition["source_sha256"] != row["sha256"]
                or not all("Repeated design structures" in text for text in (html, context, context_html))
                or "recognition.json" not in html):
            raise ValueError(f"Missing recognition evidence or presentation: {data}")
        with ZipFile(data / "analysis.zip") as archive:
            if archive.read("report/recognition.json") != (data / "report/recognition.json").read_bytes():
                raise ValueError(f"Archive recognition evidence mismatch: {data}")
            if archive.testzip() is not None or archive.read("report/design-context.md") != (data / "report/design-context.md").read_bytes() or archive.read("report/report.md") != (data / "report/report.md").read_bytes() or archive.read("revision.yml") != (data.parent / "revision.yml").read_bytes():
                raise ValueError(f"Archive differs from accepted revision reports: {data}")
        settings = project / "models" / owner / "analysis.yml"
        config = yaml.safe_load(settings.read_text()) if settings.exists() else {}
        _verify_reproduction(site, data, row, html, config.get("forge_reproduction", False))
        _verify_parameter_review(site, data, row, config.get("forge_reproduction", False))
        enabled = config.get("step_previews", False)
        steps_path = data / "steps/manifest.json"
        if enabled != steps_path.is_file():
            raise ValueError(f"Timeline preview option mismatch: {data}")
        if enabled:
            steps = json.loads(steps_path.read_text())
            gallery_html = (site / "analysis" / owner / f"{revision}-steps" / "index.html").read_text()
            if html.index("data-hextra-search-id=\"native-timeline-step-views\"") > html.index("data-hextra-search-id=\"design-overview\""):
                raise ValueError(f"Timeline gallery not visible before report: {data}")
            if steps["source_sha256"] != row["sha256"] or not steps["source_unchanged"]:
                raise ValueError(f"Timeline preview source mismatch: {data}")
            if len(steps["steps"]) != row["features"]:
                raise ValueError(f"Timeline coverage mismatch: {data}")
            for step in steps["steps"]:
                if step["image"]:
                    image = (data / "steps" / step["image"]).read_bytes()
                    if not image.startswith(b"\x89PNG\r\n\x1a\n") or hashlib.sha256(image).hexdigest() != step["image_sha256"] or step["image"] not in html or step["image"] not in gallery_html:
                        raise ValueError(f"Invalid timeline preview: {step}")
            if "Native timeline step views" not in html or list((data / "steps").glob("*.sc")):
                raise ValueError(f"Missing timeline presentation or unexpected intermediates: {data}")
        if "Revision history" not in (site / "analysis" / owner / "index.html").read_text():
            raise ValueError(f"Missing model history: {owner}")
    print("ANALYSIS_SITE_VERIFIED", len(rows), flush=True)


def _verify_reproduction(site, data, row, html, enabled):
    root = data / "reproduction"
    manifest = root / "reproduction.json"
    if enabled != manifest.is_file():
        raise ValueError(f"Forge reproduction option mismatch: {data}")
    if not enabled:
        if "forge_reproduction" in row:
            raise ValueError(f"Unexpected reproduction status: {data}")
        return
    result = json.loads(manifest.read_text())
    status = result["status"]
    if (result["schema"] != "forge-reproduction/1"
            or result["source_sha256"] != row["sha256"]
            or not result["source_unchanged"]
            or status not in {"pass", "different", "unsupported", "blocked"}
            or row["forge_reproduction"] != status):
        raise ValueError(f"Invalid reproduction evidence: {data}")
    owner, revision = row["analysis"], row["revision"]
    detail = (site / "analysis" / owner / f"{revision}-reproduction/index.html").read_text()
    if f"{revision}-reproduction/" not in html or "reproduction.json" not in detail:
        raise ValueError(f"Missing reproduction presentation: {data}")
    with ZipFile(data / "analysis.zip") as archive:
        if archive.read("reproduction/reproduction.json") != manifest.read_bytes():
            raise ValueError(f"Reproduction archive mismatch: {data}")
        if status in {"pass", "different"}:
            for filename in ("model.py", "comparison.json", "preview.png", "surface.json"):
                asset = root / filename
                if archive.read("reproduction/" + filename) != asset.read_bytes():
                    raise ValueError(f"Reproduction archive asset mismatch: {asset}")
            if hashlib.sha256((root / "model.sc").read_bytes()).hexdigest() != result["candidate_sha256"]:
                raise ValueError(f"Reproduced model identity mismatch: {data}")
            if not all(name in detail for name in ("model.py", "model.sc", "preview.png", "comparison.json", "surface.json")):
                raise ValueError(f"Missing reproduction downloads: {data}")
            _verify_surface(root, row, result)
            if "Independent sampled surface verification" not in detail:
                raise ValueError(f"Missing surface presentation: {data}")
    print("FORGE_REPRODUCTION", owner, revision, status, flush=True)


def _verify_parameter_review(site, data, row, enabled):
    root = data / "reproduction/parametric"
    manifest = root / "review.json"
    if enabled != manifest.is_file():
        raise ValueError(f"Automatic parameter review evidence mismatch: {data}")
    if not enabled:
        if "forge_parameter_review" in row:
            raise ValueError(f"Unexpected parameter review status: {data}")
        return
    result = json.loads(manifest.read_text())
    status = result["status"]
    if (result["schema"] != "forge-parameter-review/1"
            or result["source_sha256"] != row["sha256"]
            or result["source_unchanged"] is not True
            or status not in {"pass", "different", "unsupported", "blocked", "no_candidate"}
            or status != row["forge_parameter_review"]):
        raise ValueError(f"Invalid parameter review evidence: {data}")
    owner, revision = row["analysis"], row["revision"]
    detail = (site / "analysis" / owner / f"{revision}-reproduction/index.html").read_text()
    if "Parametric review candidate" not in detail or "parametric/review.json" not in detail:
        raise ValueError(f"Missing parameter review presentation: {data}")
    with ZipFile(data / "analysis.zip") as archive:
        if archive.read("reproduction/parametric/review.json") != manifest.read_bytes():
            raise ValueError(f"Parameter review archive mismatch: {data}")
        series = result.get("profile_series", [])
        mirrors = result.get("mirrored_profiles", [])
        if status == "no_candidate":
            if (result["proposals"] or series or mirrors or (root / "default").exists()
                    or (root / "edit").exists() or (root / "edits").exists()):
                raise ValueError(f"Unexpected native candidate for no_candidate: {data}")
        if status == "pass":
            default = result["default_reproduction"]
            if (row["forge_reproduction"] != "pass"
                    or default["status"] != "pass" or default["surface_status"] != "pass"
                    or default["source_sha256"] != row["sha256"]
                    or default["candidate_sha256"] != hashlib.sha256(
                        (root / "default/model.sc").read_bytes()).hexdigest()):
                raise ValueError(f"Invalid default candidate evidence: {data}")
            _verify_surface(root / "default", row, default)
            for name in ("comparison.json", "surface.json", "reproduction.json"):
                asset = "default/" + name
                if (archive.read("reproduction/parametric/" + asset) != (root / asset).read_bytes()
                        or "parametric/" + asset not in detail):
                    raise ValueError(f"Missing or mismatched default verification evidence: {asset}")
            families = result.get("selected_families")
            if families is None:
                families = [result["proposal"]]
            trials = result.get("edit_trials")
            if trials is None:
                trials = [dict(result["edit"], parameter=families[0]["parameter"], path="edit")]
            if len(families) != len(trials) or not (families or series or mirrors):
                raise ValueError(f"Incomplete improvement evidence: {data}")
            parts = ["default"]
            seen = set()
            for index, (proposal, edit) in enumerate(zip(families, trials)):
                name = proposal["parameter"]
                part = "edit" if index == 0 else "edits/" + name
                if (name in seen or proposal not in result["proposals"]
                        or edit["parameter"] != name or edit["path"] != part
                        or edit["status"] != "pass" or not edit["checks"]
                        or not all(value is True for value in edit["checks"].values())
                        or len(edit["observed_radii_mm"]) != len(proposal["feature_ids"])
                        or not math.isclose(edit["old_diameter_mm"], proposal["default_mm"],
                                            rel_tol=0, abs_tol=1e-8)
                        or not math.isclose(edit["new_diameter_mm"] - edit["old_diameter_mm"],
                                            result["test_delta_mm"], rel_tol=0, abs_tol=1e-8)
                        or not all(math.isclose(v, edit["new_diameter_mm"] / 2,
                                                rel_tol=0, abs_tol=1e-8)
                                   for v in edit["observed_radii_mm"])):
                    raise ValueError(f"Invalid independent parameter edit: {name}")
                if "edit_trials" in result and edit["candidate_sha256"] != hashlib.sha256(
                        (root / part / "model.sc").read_bytes()).hexdigest():
                    raise ValueError(f"Edited model identity mismatch: {part}")
                seen.add(name)
                parts.append(part)
            if trials and "Controlled diameter edit" not in detail:
                raise ValueError(f"Missing controlled edit presentation: {data}")
            if series or mirrors:
                if (result["profile_default_geometry"] != "pass"
                        or result["profile_edit_qualification"] != "not_tested"
                        or result["candidate_lines"] >= result["baseline_lines"]):
                    raise ValueError(f"Invalid progressive profile evidence: {data}")
            if series:
                if "Progressive profile compaction" not in detail:
                    raise ValueError(f"Missing progressive profile presentation: {data}")
                for run in series:
                    if (run["count"] < 3 or len(run["sketch_ids"]) != run["count"]
                            or len(run["extrude_ids"]) != run["count"]
                            or not 0 <= run["maximum_fit_residual_mm"] <= run["fit_tolerance_mm"]
                            or run["fit_tolerance_mm"] != 1e-10):
                        raise ValueError(f"Invalid affine profile evidence: {data}")
            if mirrors:
                _verify_mirrors(mirrors, detail, data)
            for part in parts:
                for name in ("model.py", "preview.png"):
                    asset = part + "/" + name
                    if archive.read("reproduction/parametric/" + asset) != (root / asset).read_bytes() or "parametric/" + asset not in detail:
                        raise ValueError(f"Parameter review asset mismatch: {asset}")
                if not (root / part / "model.sc").is_file() or f"parametric/{part}/model.sc" not in detail:
                    raise ValueError(f"Missing native review download: {part}")
    print("FORGE_PARAMETER_REVIEW", owner, revision, status, flush=True)


def _verify_surface(root, row, result):
    """Check independent sampled surface evidence for any reproduced default."""
    surface = json.loads((root / "surface.json").read_text())
    if (surface["schema"] != "surface-comparison/1"
            or surface["source_export"]["source_sha256"] != row["sha256"]
            or surface["candidate_export"]["source_sha256"] != result["candidate_sha256"]):
        raise ValueError(f"Invalid surface identity: {root}")
    maxima = [surface[key]["max_mm"] for key in
              ("source_to_candidate", "candidate_to_source")]
    if (not all(math.isfinite(value) and value >= 0 for value in maxima)
            or surface["tolerance_mm"] != 0.05
            or result["surface_max_mm"] != max(maxima)
            or result["surface_status"] != surface["status"]
            or surface["status"] != ("pass" if max(maxima) <= 0.05 else "different")):
        raise ValueError(f"Inconsistent surface comparison: {root}")
    expected = "pass" if (result["checks_passed"] == result["checks_total"]
                          and surface["status"] == "pass") else "different"
    if result["status"] != expected:
        raise ValueError(f"Incorrect combined reproduction status: {root}")


def _verify_mirrors(mirrors, detail, data):
    if "Mirrored profile reuse" not in detail:
        raise ValueError(f"Missing mirrored profile presentation: {data}")
    for run in mirrors:
        count = run["count"]
        transforms = run["sign_transforms"]
        if (type(count) is not int or not 3 <= count <= 4
                or len(run["sketch_ids"]) != count
                or len(set(run["sketch_ids"])) != count
                or len(run["extrude_ids"]) != count
                or len(set(run["extrude_ids"])) != count
                or len(transforms) != count
                or transforms[0] != [1, 1]
                or any(not isinstance(signs, list) or len(signs) != 2
                       or any(type(value) is not int or value not in (-1, 1)
                              for value in signs) for signs in transforms)
                or len({tuple(signs) for signs in transforms}) != count
                or not 0 <= run["maximum_match_residual_mm"] <= run["match_tolerance_mm"]
                or run["match_tolerance_mm"] != 1e-10
                or run["source_lines_after"] >= run["source_lines_before"]):
            raise ValueError(f"Invalid mirrored profile evidence: {data}")
