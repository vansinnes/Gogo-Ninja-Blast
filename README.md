# GoGo Ninja Blast! for Godot

Import `project.godot` in the standard 64-bit Godot 4.5 or later editor and press **F6** with Main.tscn open, or **F5** to launch the project. The GDExtension libraries for Windows and Linux are bundled. On first opening the project, let Godot finish importing the art and audio.

| Input | Action |
| --- | --- |
| A / D or arrow keys | Move |
| Space or W | Jump / double jump |
| Mouse and left click | Aim and slash. Hold to chain slashes |
| Shift | Dash |
| P or Escape | Pause |
| H | Controls |
| M / F | Sound / fullscreen |

Click the **DevMode** button to switch it on or off, or hold and drag it to move it. While it is on, the ninja is invincible and can fly, and the music is silent. Hold Space, W or Up to rise and S or Down to descend.

The campaign goes from Moonlit Roofs through Moon Gate Temple, Jade Falls and Ember Keep, then ends with the Oni King at Eclipse Shrine.

Three enemies join the patrols, throwers and fliers:

- **Fuse Brute** plants its feet and fires a bazooka rocket that explodes on contact. Cut the rocket in the air to set it off harmlessly.
- **Lantern Drone** hovers out of reach and draws a dashed line before its laser. The aim locks when the line turns pink, so move or dash then.
- **Kite Runner** crouches, then springs and glides at you, and can follow you to a nearby ledge.

## Edit or build

`Main.tscn` and `main.gd` handle presentation, input and sound in Godot. Stage layouts, combat tuning and rules are in `native/Run.h`. `native/Paint.h` builds sprite commands that `main.gd` draws using Godot textures. The C++ extension passes only numeric commands to the renderer.

The bundled libraries let you open and run the project without compiling. After making C++ changes, close Godot, extract `native/godot-cpp-source.zip` inside `native` to create the `native/godot-cpp` folder (or set `GODOT_CPP` to a godot-cpp 4.5 checkout), then run one of these commands from `native` with SCons and the matching C++ toolchain installed.

- Windows x64 with Visual Studio Build Tools — `scons platform=windows target=template_release arch=x86_64`
- Linux x64 with GCC — `scons platform=linux target=template_release arch=x86_64`

To export for Windows, install the editor's matching export templates and use **Project > Export > Windows Desktop**. Keep the generated Godot DLL alongside the exported executable.
