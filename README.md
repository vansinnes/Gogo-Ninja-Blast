# GoGo Ninja Blast! for Godot

Import `project.godot` in the standard 64-bit Godot 4.5 or later editor and press **F6** with Main.tscn open, or **F5** to launch the project. The GDExtension libraries for Windows and Linux are bundled. On first opening the project, let Godot finish importing the art and audio.

| Input | Action |
| --- | --- |
| A / D or arrow keys | Move |
| Space or W | Jump / double jump |
| Mouse and left click | Aim and slash. Hold to chain slashes |
| S or Down | Crouch. Move while crouched to sneak |
| Shift | Dash |
| P or Escape | Pause |
| H | Controls |
| M / F | Sound / fullscreen |

Press **§** (the key left of 1) for the hidden dev menu, which pauses the game. Use the mouse, or the arrow keys and Enter. It is always closed, with everything at its default, when the game starts.

- **God mode**: nothing kills or stuns you. Falling puts you back on the last solid ground.
- **Fly**: hold Space, W or Up to rise and S or Down to descend.
- **Music**: turns only the music off.
- **Go to level**: starts a new run at any of the five stages.

Every slash draws the katana from the scabbard on the ninja's belt and puts it back afterwards. A double jump is a set of two front flips, and you can slash or dash out of it.

One hit is fatal, and you return to the last checkpoint. Crouching ducks the stars, rockets and fliers that pass at head height, but not lasers or enemies on the ground. Every 8 gems are worth 200 bonus points.

The campaign goes from Moonlit Roofs through Moon Gate Temple, Jade Falls and Ember Keep, then ends with the Oni King at Eclipse Shrine.

The Oni King repeats four attacks, and fights faster below half health:

- **Star volley**: two waves of stars, each aimed at where you are when he throws it.
- **Upward slash**: closes in, drops his blade behind him, then cuts from the ground to above his head. Back away or dash behind him. It reaches the side ledges.
- **Charge**: jump over it or dash through. He is stunned for 2 seconds afterwards and safe to touch, so this is the time to hit him.
- **Pillars**: stand between the marked columns.

After the volley and the pillars he leaps across the arena. Be in the air when he lands, or the shock stuns you for 2 seconds, on the ledges too. Dashing does not avoid it.

Three enemies join the patrols, throwers and fliers:

- **Fuse Brute** plants its feet and fires a bazooka rocket that explodes on contact. Crouch under it or jump over it. Cutting it sets off a much wider blast that reaches you, unless you are dashing.
- **Lantern Drone** hovers out of reach and draws a dashed line before its laser. The aim locks when the line turns pink, so move or dash then.
- **Kite Runner** crouches, then springs and glides at you, and can follow you to a nearby ledge.

## Edit or build

`Main.tscn` and `main.gd` handle presentation, input and sound in Godot. Stage layouts, combat tuning and rules are in `native/Run.h`. `native/Paint.h` builds sprite commands that `main.gd` draws using Godot textures. The C++ extension passes only numeric commands to the renderer.

`stage_view.gd` and `shaders/` draw Moonlit Roofs in layers: a parallax backdrop with mist, lit sprites, glows, bloom and then the HUD. The backdrop layers are `art/RoofsFar.png`, `RoofsMid.png` and `RoofsNear.png`. The other stages and the title screen are drawn directly by `main.gd`.

The bundled libraries let you open and run the project without compiling. After making C++ changes, close Godot, extract `native/godot-cpp-source.zip` inside `native` to create the `native/godot-cpp` folder (or set `GODOT_CPP` to a godot-cpp 4.5 checkout), then run one of these commands from `native` with SCons and the matching C++ toolchain installed.

- Windows x64 with Visual Studio Build Tools — `scons platform=windows target=template_release arch=x86_64`
- Linux x64 with GCC — `scons platform=linux target=template_release arch=x86_64`

To export for Windows, install the editor's matching export templates and use **Project > Export > Windows Desktop**. Keep the generated Godot DLL alongside the exported executable.
