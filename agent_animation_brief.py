"""Validate and render animation briefs for AI agents.

A brief is JSON: title, style, fps, duration_seconds, characters, shots.
Validation returns clear, specific errors; rendering produces a clean
Markdown production brief an agent (or human) can execute from.
"""
import argparse
import json
import sys


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_brief(data):
    """Return a list of validation error strings (empty = valid)."""
    errors = []
    if not isinstance(data, dict):
        return ["brief must be a JSON object"]
    for field in ("title", "style"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"'{field}' must be a non-empty string")
    fps = data.get("fps")
    if not _is_number(fps) or fps <= 0:
        errors.append("'fps' must be a positive number")
    duration = data.get("duration_seconds")
    if not _is_number(duration) or duration <= 0:
        errors.append("'duration_seconds' must be a positive number")

    characters = data.get("characters")
    if not isinstance(characters, list) or not characters:
        errors.append("'characters' must be a non-empty list")
        characters = []
    for i, char in enumerate(characters):
        if not isinstance(char, dict) or not str(char.get("name", "")).strip():
            errors.append(f"characters[{i}] must be an object with a non-empty 'name'")

    shots = data.get("shots")
    if not isinstance(shots, list) or not shots:
        errors.append("'shots' must be a non-empty list")
        shots = []
    seen_ids = set()
    shot_total = 0.0
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            errors.append(f"shots[{i}] must be an object")
            continue
        shot_id = shot.get("id")
        if shot_id is None or str(shot_id).strip() == "":
            errors.append(f"shots[{i}] is missing an 'id'")
        elif str(shot_id) in seen_ids:
            errors.append(f"duplicate shot id {shot_id!r}")
        else:
            seen_ids.add(str(shot_id))
        if not str(shot.get("description", "")).strip():
            errors.append(f"shots[{i}] is missing a 'description'")
        shot_duration = shot.get("duration_seconds")
        if not _is_number(shot_duration) or shot_duration <= 0:
            errors.append(f"shots[{i}] 'duration_seconds' must be a positive number")
        else:
            shot_total += shot_duration
    if shots and _is_number(duration) and duration > 0 and abs(shot_total - duration) > 0.5:
        errors.append(f"shot durations sum to {shot_total:g}s but brief duration is "
                      f"{duration:g}s (must match within 0.5s)")
    return errors


def render_brief(data):
    """Render a valid brief as Markdown. Raises ValueError if invalid."""
    errors = validate_brief(data)
    if errors:
        raise ValueError("invalid brief:\n- " + "\n- ".join(errors))
    fps = data["fps"]
    lines = [
        f"# Animation Brief: {data['title']}",
        "",
        f"- **Style:** {data['style']}",
        f"- **Frame rate:** {fps:g} fps",
        f"- **Duration:** {data['duration_seconds']:g}s "
        f"({round(data['duration_seconds'] * fps)} frames)",
        f"- **Shots:** {len(data['shots'])}",
        "",
        "## Characters",
        "",
    ]
    for char in data["characters"]:
        role = f" — {char['role']}" if char.get("role") else ""
        notes = f" ({char['notes']})" if char.get("notes") else ""
        lines.append(f"- **{char['name']}**{role}{notes}")
    lines += ["", "## Shots", "",
              "| Shot | Duration | Frames | Camera | Description |",
              "|------|----------|--------|--------|-------------|"]
    for shot in data["shots"]:
        camera = shot.get("camera", "static")
        frames = round(shot["duration_seconds"] * fps)
        description = str(shot["description"]).replace("|", "\\|")
        lines.append(f"| {shot['id']} | {shot['duration_seconds']:g}s | {frames} | "
                     f"{camera} | {description} |")
    lines.append("")
    return "\n".join(lines)


EXAMPLE_BRIEF = {
    "title": "Dragon Egg Heist",
    "style": "matte 3D, warm daylight",
    "fps": 24,
    "duration_seconds": 6,
    "characters": [{"name": "Nova", "role": "thief"}, {"name": "Ember", "role": "baby dragon"}],
    "shots": [
        {"id": 1, "description": "Nova tiptoes past the sleeping dragon",
         "duration_seconds": 3, "camera": "slow dolly in"},
        {"id": 2, "description": "Egg cracks, Ember pops out, Nova gasps",
         "duration_seconds": 3, "camera": "close-up"},
    ],
}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate/render animation briefs.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("validate", "check a brief JSON file"),
                            ("render", "render a brief JSON file as Markdown")]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument("path", help="path to brief JSON (or - for stdin)")
    sub.add_parser("example", help="print an example brief JSON")
    args = parser.parse_args(argv)
    if args.command == "example":
        print(json.dumps(EXAMPLE_BRIEF, indent=2))
        return 0
    try:
        text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        data = json.loads(text)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read brief: {exc}", file=sys.stderr)
        return 2
    errors = validate_brief(data)
    if args.command == "validate":
        if errors:
            print("INVALID:")
            for error in errors:
                print(f"- {error}")
            return 1
        print("VALID")
        return 0
    if errors:
        print("error: invalid brief:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 1
    print(render_brief(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
