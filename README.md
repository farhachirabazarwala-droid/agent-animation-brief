# agent-animation-brief

Validate an animation brief JSON and render it as a clean Markdown production brief for AI agents.

## Features

- Schema: `title`, `style`, `fps`, `duration_seconds`, `characters` (name, optional role/notes), `shots` (id, description, duration_seconds, optional camera)
- Clear, specific validation errors — missing fields, duplicate shot ids, and shot durations that don't sum to the brief duration (within 0.5s)
- Renders a Markdown brief with frame counts per shot
- Built-in example brief to start from
- Pure Python standard library; importable (`validate_brief`, `render_brief`, `EXAMPLE_BRIEF`)

## Usage

```bash
python3 agent_animation_brief.py example > brief.json
python3 agent_animation_brief.py validate brief.json
# VALID
python3 agent_animation_brief.py render brief.json
```

Output:

```markdown
# Animation Brief: Dragon Egg Heist

- **Style:** matte 3D, warm daylight
- **Frame rate:** 24 fps
- **Duration:** 6s (144 frames)
- **Shots:** 2

## Characters

- **Nova** — thief
- **Ember** — baby dragon

## Shots

| Shot | Duration | Frames | Camera | Description |
|------|----------|--------|--------|-------------|
| 1 | 3s | 72 | slow dolly in | Nova tiptoes past the sleeping dragon |
| 2 | 3s | 72 | close-up | Egg cracks, Ember pops out, Nova gasps |
```

In Python:

```python
from agent_animation_brief import validate_brief, render_brief, EXAMPLE_BRIEF
validate_brief(EXAMPLE_BRIEF)   # []
validate_brief({"title": "X"})  # ["'style' must be a non-empty string", ...]
```

## Tests

```bash
python3 -m unittest discover
```

## License

MIT — see [LICENSE](LICENSE).
