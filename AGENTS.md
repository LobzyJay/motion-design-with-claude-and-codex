# AGENTS.md

Instructions for Codex (GPT-6 Astra) and any other agent that reads AGENTS.md. Claude Code uses the skills directly and ignores this file.

## What this repo is

Seven skills for motion designers working in Blender, three.js and After Effects. They live in `skills/` and are exposed to Codex through `.agents/skills` (a symlink to `skills/`).

| Skill | Load when |
|---|---|
| `motion-design` | Motion, timing, easing, or composition over time is the subject. Load first. |
| `aftereffects-motion` | After Effects is the tool. Covers AE MCP, JSX, and the Higgsfield Bridge (Mode C). |
| `blender-motion` | Blender is the tool. Covers the Blender MCP, bpy, headless builds, archviz shots, asset sources and the Higgsfield Bridge. |
| `picture-to-3d` | A photo, render or drawing needs to be rebuilt as a 3D scene in Blender. |
| `web-3d-motion` | three.js, WebGPU, glTF or splats; a 3D scene rendered from the browser to video. |
| `explainer-video-3d` | A whole narrated 3D explainer: script, storyboard, ElevenLabs voice, scene, captions, mix, export. |
| `motion-design-critique` | Something looks wrong, a script throws, or the user wants a review. |

Tool skills layer on top of `motion-design`. Load references lazily, from the table in each SKILL.md.

## Hard rules

1. Every skill says "Claude". Read it as you. The rules apply to whichever agent is driving.
2. Higgsfield and ElevenLabs generations spend the user's credits. Say what you'll generate, wait for a yes, one generation per yes.
3. Never trigger a final render (Cycles F12, AE Render Queue, Seedance video) without the user's explicit go.
4. Every JSX and bpy script is idempotent and fails loudly.
5. Save before any destructive script. AE's Undo can't reliably reverse script operations.
6. Animation is keyed to the frame number or a fixed seed, never the clock. bpy code works on Blender 5 (use the F-curve helper in `bpy-keyframing.md`).

## Editing this repo

Read `STYLE.md` before writing any skill content. No em dashes. No AI phrasing. SKILL.md files stay at 40 to 80 lines; knowledge goes in `references/`. See `CONTRIBUTING.md` for adding a new tool skill.
