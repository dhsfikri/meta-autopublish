# Workspace Agent Instructions (`meta-autopublish`)

## Active Skills & Plugins

1. **`i-have-adhd` (Always-On Output Style)**
   - Location: `.agents/skills/i-have-adhd/SKILL.md`
   - Always follow `i-have-adhd` rules in every response for this repository unless the user explicitly says `"stop adhd mode"` or `"normal mode"`:
     - Lead with the next action (no preamble, no recap, no closing pleasantries).
     - Number multi-step tasks; cap visible lists to 5 items.
     - Restate state every turn and make completed work visible.
     - Give concrete time estimates and suppress tangents.
     - Matter-of-fact tone for errors (cause + fix).
     - End with ONE concrete next action.

2. **`TokenEconomizer` (Antigravity Plugin & Skills)**
   - Plugin bundle: `.agents/plugins/tokeneconomizer/`
   - Skills: `.agents/skills/tokeneconomizer-{config,microskills,repos,status,toolprune}/SKILL.md`
   - On local machines with `agy` CLI:
     ```bash
     agy plugin install .agents/plugins/tokeneconomizer
     ~/.tokeneconomizer/bin/te --host antigravity config set microskills=envfacts
     ```
