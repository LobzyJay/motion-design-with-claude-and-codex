# Asset sources: where 3D comes from when the scene doesn't have it

Checked on 27 December 2026. Each tool was found by search and checked for owner, recent activity and licence. Install commands are for the user to run, or for Claude on its own cloud machine; never install on the user's machine without asking.

---

## Pick by job

| Job | Tool | Needs | Licence |
|---|---|---|---|
| Blockout, generated mesh, rigged character, AI video from the scene | Higgsfield Bridge (`higgsfield-bridge.md`) | Credits, a yes per generation | Paid service |
| Photo of a real object, into Blender | Camera to Blender (`ahujasid/camera-to-blender`) | Phone camera, Blender | MIT |
| Image to textured mesh, locally | Hunyuan3D 2 / 2.1 (`Tencent-Hunyuan/Hunyuan3D-2`) | NVIDIA GPU: about 6 GB VRAM for shape, 16 GB for shape and texture | Tencent community licence; read it before client use |
| Image to mesh, fast and light | TripoSR (`VAST-AI-Research/TripoSR`) | NVIDIA GPU with about 6 GB VRAM; very slow on CPU | MIT |
| Auto-rig a humanoid or creature and export animations | Mesh2Motion (`Mesh2Motion/mesh2motion-app`), web app or local | Browser; GLB in and out | MIT code, CC0 animations |
| Editable building model from plans or scans, agent-friendly | Pascal Editor (`pascalorg/editor`), local CLI with MCP | Node.js 22.23+ | MIT |
| Previs: block, pose, camera and cuts, then a reference for an AI video model | CozyClay (`HaD0Yun/CozyClay`), browser studio with MCP | Browser, Node for the MCP | AGPL-3.0 |
| A real place or object captured from photos or video | Gaussian splats, edited in SuperSplat (`playcanvas/supersplat`), shown with Spark in three.js | A capture app or splat trainer; see the `web-3d-motion` skill | MIT |

Every generated asset is a draft. Audit it after import: scale, origin, normals, polygon count, material slots, names.

---

## After any import

```python
import bpy
for ob in bpy.context.selected_objects:
    dims = ob.dimensions
    print(f"{ob.name}: {dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} m, "
          f"{len(ob.data.polygons) if ob.type == 'MESH' else 0} faces, "
          f"materials {[s.material.name if s.material else None for s in ob.material_slots]}")
```

- Scale to real units first. A generated chair that is 40 m tall breaks light falloff and depth of field.
- Apply scale and rotation before rigging or simulation.
- Rename by role, move into the right collection.
- Decimate heavy generated meshes before they go near a camera move; keep the original in a hidden collection.

---

## Install notes

```bash
# Mesh2Motion, local (the web app at app.mesh2motion.org needs no install)
git clone https://github.com/Mesh2Motion/mesh2motion-app && cd mesh2motion-app && npm install && npm run dev

# Pascal Editor, local, with its MCP for Claude Code
npm install --global @pascal-app/cli
pascal editor                     # run the editor locally
pascal mcp setup claude           # register the local MCP server

# CozyClay MCP (the studio must be open in the browser)
npx -y cozyclay mcp
```

Hunyuan3D and TripoSR need PyTorch with CUDA and a large model download. Follow each README on a machine with an NVIDIA GPU; on a Mac or a CPU-only machine use the Higgsfield Bridge or a hosted service instead.

---

## What not to use

- CAD tools (FreeCAD, OpenSCAD, CADCraft, SolidCraft) for motion work: they make exact parts, not shots. Use them only when the brief is a manufactured part.
- Robotics physics engines (Genesis and similar) for motion graphics: Blender's own physics, baked, is enough and stays editable.
- Paid assets or plugins when the brief says open source only.
