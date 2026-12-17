"""Cross-reference checks on a construction drawing set before it goes to permit.

Plan reviewers send sets back for coordination errors that are tedious to find by hand. This works
on the text a drawing set already has (sheet index, callouts and tags extracted from each sheet,
spec sections) and finds:
- callouts to sheets or details that don't exist (e.g. 'SEE 5/A-501' when A-501 isn't in the set,
  or A-501 has no detail 5);
- sheets in the index that are missing from the set, and sheets in the set not in the index;
- door and window tags on plans with no row in the schedule, and schedule rows used nowhere;
- the same item given different values on drawings and in the spec (fire rating, ceiling height)."""
import re

CALLOUT = re.compile(r"\b(\d{1,2})/([A-Z]{1,2}-?\d{3})\b")


def callout_errors(sheets):
    out = []
    for sid, sh in sheets.items():
        for note in sh["notes"]:
            for det, target in CALLOUT.findall(note):
                if target not in sheets:
                    out.append({"sheet": sid, "issue": f"callout {det}/{target} points to a sheet not in the set", "text": note})
                elif det not in sheets[target].get("details", []):
                    out.append({"sheet": sid, "issue": f"callout {det}/{target}: {target} has no detail {det}", "text": note})
    return out


def index_errors(index, sheets):
    out = [{"sheet": s, "issue": "listed in the sheet index but missing from the set"} for s in index if s not in sheets]
    out += [{"sheet": s, "issue": "in the set but not in the sheet index"} for s in sheets if s not in index]
    return out


def schedule_errors(sheets, schedules):
    out, used = [], {}
    for sid, sh in sheets.items():
        for kind, tags in sh.get("tags", {}).items():
            for t in tags:
                used.setdefault(kind, set()).add(t)
                if t not in schedules.get(kind, {}):
                    out.append({"sheet": sid, "issue": f"{kind} tag {t} has no row in the {kind} schedule"})
    for kind, rows in schedules.items():
        for t in rows:
            if t not in used.get(kind, set()):
                out.append({"sheet": "schedule", "issue": f"{kind} schedule row {t} is not used on any plan"})
    return out


def spec_conflicts(drawing_values, spec_values):
    out = []
    for key, dv in drawing_values.items():
        sv = spec_values.get(key)
        if sv is not None and sv["value"] != dv["value"]:
            out.append({"sheet": dv["sheet"], "issue": f"{key}: drawings say {dv['value']}, spec {sv['section']} says {sv['value']}"})
    return out


def review(dset):
    findings = (callout_errors(dset["sheets"]) + index_errors(dset["index"], dset["sheets"])
                + schedule_errors(dset["sheets"], dset["schedules"]) + spec_conflicts(dset["drawing_values"], dset["spec_values"]))
    return sorted(findings, key=lambda f: f["sheet"])
