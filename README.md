# GoGo Ninja Blast! for Godot

Import `project.godot` in the standard 64-bit Godot 4.5 or later editor and press **F6** with Main.tscn open, or **F5** to launch the project. The GDExtension libraries for Windows and Linux are bundled. On first opening the project, let Godot finish importing the art and audio.

| Keyboard and mouse | Controller | Action |
| --- | --- | --- |
| A / D or arrow keys | Left stick or D-pad | Move |
| Space or W | A or LB | Jump / double jump |
| Move into a wall in the air, then Space | Left stick, then A | Hold on, slide and wall jump |
| Mouse and left click | Right stick, and X, RB or RT | Aim and slash. Hold to keep slashing |
| Right click | Y | Tornado, when the ULT gauge is full |
| S or Down | Down | Crouch. Move while crouched to sneak |
| Shift | B or LT | Dash |
| P or Escape | Menu (Start) | Pause |
| H | View (Back) | Controls |
| M / F | | Sound / fullscreen |
| G | Graphics in the title menu | Graphics: classic, light or full |

Plug in a controller at any time and press a button. The game uses whatever you touched last, so there is nothing to set. Buttons go by their place, so A is Cross on a PlayStation controller and B on a Nintendo one, and the Controls screen shows the names for yours. Leave the right stick alone and he slashes the way he moves or looks, or up, or down in the air. In menus, pick with the left stick or D-pad, confirm with A and go back with B. The game pauses if the controller disconnects.

**G** works at any time, and the title menu has the same setting. The game remembers your choice:

- **Full** draws everything. The game starts with it.
- **Light** keeps the lighting, but draws the stages in larger pixels and without light shafts. This is far less work for the graphics card.
- **Classic** draws the plain sprites, without any shaders. Pick it if the game is slow or looks wrong.

Until you choose one, the game goes down one step by itself when it stays under 40 frames a second for a few seconds. That lasts until you close it.

Press **§** (the key left of 1) for the hidden dev menu, which pauses the game. Use the mouse, or the arrow keys and Enter. It is always closed, with everything at its default, when the game starts.

- **God mode**: nothing kills or stuns you. Falling puts you back on the last solid ground.
- **Fly**: hold Space, W or Up to rise and S or Down to descend.
- **Music**: turns only the music off.
- **Go to level**: starts a new run at any of the five stages. **Undead King** below them goes straight to the second half of the last fight.

The ninja carries his katana in a scabbard behind his back. Every slash is one motion: he pulls it over his shoulder and cuts through your aim. A rest of 0.2 seconds follows each slash, so make them count. A double jump is a set of two front flips, and you can slash or dash out of it.

**The tornado** is his ultimate. Every kill fills an eighth of the ULT gauge, crows included, and right click spends a full one. For 2 seconds he spins inside a tornado of lightning that strikes everything around him, ten times over, and each hit does 50% more damage than a slash. It cuts stars, crows and lanterns too. He can walk in it, but not jump, dash or hold on to walls, and nothing can hurt him except a fall. The gauge carries over to the next stage. After a fall it is as full as it was at the checkpoint.

Walls are solid, and he can hold on to them. Move into one in the air and he grabs it, hangs there for a moment, and then slides down with his katana in the wall. He cannot run up it. Jump kicks him off to the other side, and steering away or a dash lets go. Hold down to slide faster. A wall helps only once: to hang on again, or for a full kick, he has to reach another wall or the ground. So kick from wall to wall. Each of the first four stages has two climbs like that, with gems on the way. In Jade Falls and Ember Keep some of the walls have thorns, which are deadly.

**The story** plays the first time you press Start Game: how the Oni King took your master, and why you are after him. It lasts a little over a minute. Hold Space, or the jump button on a controller, to skip it. Press **T** on the title screen (Y on a controller) to watch it again.

One hit is fatal, and you return to the last checkpoint. Crouching ducks the stars, rockets and fliers that pass at head height, but not lasers or enemies on the ground. Every 8 gems are worth 200 bonus points.

The campaign goes from Moonlit Roofs through Moon Gate Temple, Jade Falls and Ember Keep, then ends with the Oni King at Eclipse Shrine.

Once he falls for good, a run that makes the ten best goes on the **high scores**, and you enter a name of up to ten letters. Type it and press Enter, click the letters on screen, or pick them with the left stick or D-pad: A picks, B deletes and Start finishes. The game offers the last name again. **High scores** in the title menu shows the list, which is kept on your computer only.

The Oni King makes an entrance: he walks in under the eclipse, his eyes light up, and his name fills the screen. Press Space, or the jump button on a controller, to skip it. It plays when you reach the shrine, but not when you retry after a fall.

The Oni King repeats four attacks, and fights faster below half health:

- **Star volley**: two waves of stars, each aimed at where you are when he throws it.
- **Upward slash**: closes in, drops his blade behind him, then cuts from the ground to above his head. Back away or dash behind him. It reaches the side ledges.
- **Charge**: jump over it or dash through. He is stunned for 2 seconds afterwards and safe to touch, so this is the time to hit him.
- **Arrow storm**: fire arrows fly up past the eclipse and rain down in waves, three at first and four below half health. Gold lanes and arrows on the ground show where each wave will land, about a second ahead, and one of them is always where you stand, so keep moving. They flash white just before it lands. The ledges give no shelter, and arrows cannot be cut.

At 30% health he rages. He roars, which pushes you back and lets nothing harm him, and adds a new attack:

- **Cutline**: he sheathes his blade, a thin line shows the height of your waist, and then he cuts across the whole arena in both directions. Jump over it, crouch under it or dash through it. On a ledge, it comes at that height instead.

After the volley and the arrow storm he leaps across the arena. Be in the air when he lands, or the shock stuns you for 2 seconds, on the ledges too. Dashing does not avoid it.

**When his health runs out, he comes back.** The shrine turns into a graveyard, and he rises from it as the **Undead King**, with a new green bar. Press jump to skip that scene too. If you fall after this, you retry from his second life, not from the start of the fight. He has four new spells:

- **Grave hands**: the ground glows where the hands of the dead are about to break out. Step off it.
- **Ghost step**: he fades away, appears right beside you and cuts high and wide. Dash through him and out on the other side. He does it three times in a row, or four once he is below 40%. Then he is stunned for 2 seconds.
- **Reaping**: his blade sends waves of ghost fire across the whole arena. Jump over the low ones and crouch under the tall ones. The word on screen tells you which comes.
- **Soul flock**: skulls circle him and then hunt you down. Cut them. Each one fills the ULT gauge a little.

At 40% of the green bar he adds the last one:

- **The Giant**: a horned skeleton as large as the sky rises behind the shrine. It slams its hands down three times where you stand, and then breathes ghost fire over the whole floor. Get up on a ledge before it does. The spell wears the king out, so go for him when it ends.

Three enemies join the patrols, throwers and fliers:

- **Fuse Brute** plants its feet and fires a bazooka rocket that explodes on contact, with a wide blast if it hits you. Crouch under it or jump over it. Cutting it sets off a much wider blast that reaches you, unless you are dashing.
- **Lantern Drone** hovers out of reach and draws a dashed line before its laser. The aim locks when the line turns pink, so move or dash then.
- **Kite Runner** crouches, then springs and glides at you, and can follow you to a nearby ledge.

**Dusk Crows** fly in from the left and the right at random times in every stage but the last, so no spot is safe for long. A flashing sign at the edge of the screen shows the side and the height. One slash kills a crow. Crouch under those at head height, and jump over the low ones. Later stages send them more often and more of them in pairs, one from each side. The Oni King fights alone.

The stages themselves are alive:

- **Lightning** flickers far away over Moonlit Roofs, Jade Falls and Ember Keep. Over the first two it also strikes the roofs. A pale column marks the spot for about a second, and turns white just before the bolt lands. Step out of it. Enemies in it burn too.
- **Collapsing roofs** sag and show cracks and loose tiles. They fall in three quarters of a second after you step on one, so run straight over, and jump the hole if you come back. Enemies on them go down as well. A retry mends the roof.
- **Lanterns** on the red posts can be cut down. Aim up or jump, and slash. One that lands on an enemy hits hard, and sets the roof alight for two seconds, which burns enemies but not you. Cutting one is worth 30 points, and some drop a gem. Rocket blasts bring them down too.

## Edit or build

`Main.tscn` and `main.gd` handle input and sound in Godot. The controller buttons are in `PAD_BUTTONS` and `PAD_AXES` at the top of `main.gd`. Stage layouts, combat tuning, rules and the camera are in `native/Run.h`. `native/Paint.h` turns each frame into a list of sprite commands, in order: backdrop, scenery, fighters and effects, then the HUD and menus. The C++ extension passes only numbers to Godot. `native/BlastCanvas.cpp` describes them.

`tools/draw_ninja.py` draws every frame of the ninja into `art/Ninja.png`, and writes where the frames are to `native/HeroFrames.h`. Change his look and poses there, run it with Python 3, numpy and Pillow, and then build the libraries. `Run::pose` in `native/Paint.h` picks the frames and `Run::ninja` moves his sword arm. His scarf is not in the frames: `native/Scarf.h` moves it like cloth, with weight, momentum and air drag.

`tools/draw_enemies.py` does the same for the other enemies, their shots and the explosions. Each has its own file in `tools/foes`. The script packs them into `art/Enemies.png` and writes where the frames are to `native/Foes.h`. `Run::scene` in `native/Paint.h` picks the frames. The Oni King is not part of it: his art is `art/Boss.png`.

`tools/draw_storm.py` paints `art/Storm.png` and makes the four sounds of the Oni King's great attacks, `audio/Cue12.wav` to `Cue15.wav`.

`native/Opening.h` directs the Oni King's entrance, with all its times at the top. `tools/draw_entrance.py` paints his title card, `art/Entrance.png`, and writes `native/Entrance.h`. `tools/make_entrance_sounds.py` makes `audio/Cue16.wav` to `Cue19.wav`.

The Undead King is in `native/Undead.h`: his rebirth, his spells, his end and how all of it is drawn. The times of each spell are at the top, and his health is `undeadLife` in `native/Run.h`. `Run::victory` in `Undead.h` is the only place where the game is won. `tools/draw_undead.py` makes `art/Undead.png` from `art/Boss.png`. `tools/draw_haunt.py` paints `art/Haunt.png`, with the giant, the hands, the souls and the graves, and writes `native/Haunt.h`. `tools/draw_reborn.py` paints his second title card, `art/Reborn.png`, and writes `native/Reborn.h`. `tools/make_undead_sounds.py` makes `audio/Cue29.wav` to `Cue39.wav` and his music, `audio/Dirge.wav`.

The moves on walls, the towers and their shafts are in `native/Climb.h`. The `towers`, `thorns`, `treasures` and `guests` tables there say what stands where. `tools/make_climb_sounds.py` makes `audio/Cue25.wav` and `Cue26.wav`.

The tornado is in `native/Whirl.h`, and its numbers are in `native/Run.h`, from `furyFull` on. `tools/draw_tornado.py` paints `art/Tornado.png` and writes `native/WhirlArt.h`. `tools/make_tornado_sounds.py` makes `audio/Cue27.wav` and `Cue28.wav`.

The lightning is in `native/Lightning.h`, the collapsing roofs in `native/Crumble.h` and the lanterns in `native/Lanterns.h`. The `flaws` and `lanternPosts` tables there say where the weak roofs and the lanterns are. `tools/draw_living.py` paints `art/Living.png` and makes the sounds `audio/Cue20.wav` to `Cue24.wav`.

`tools/draw_climb.py` paints the climbing towers, their edges and thorns into `art/Climb.png`, and writes `native/ClimbArt.h`. `Run::towerArt` in `native/Climb.h` puts the pieces together.

`title_view.gd` draws the title screen, its menu, the controls screen and the cut that opens the first stage, all at the window's resolution. The title picture is four layers with their own shaders, and the scarf, mist, moonlight and sword move in those. `Run::menu` in `native/Run.h` holds the rules of the menu. `tools/draw_title.py` makes the layers and the logo from `tools/title/Title.png`. The typeface is Chakra Petch, under the licence in `fonts`.

`score_view.gd` keeps and draws the high scores and takes the names. It saves them in `user://scores.cfg`. `Run` only knows that the screen is open, and opens it after the victory screen or from the title menu.

`story/story_view.gd` directs the opening story. Its shots, sounds, lines, flashes and shakes are in tables with their times at the top, and each shot is a function that draws one moment of it. `main.gd` holds the game still meanwhile. It remembers that the story was seen in `user://story.cfg`, so delete that file to start with the story again. The scripts in `tools/story` draw the `art/Story*.png` sheets, write the tables of their frames in `story`, and make the music and sounds `audio/Story*.ogg`. Run each from the project folder, such as `python3 tools/story/fighters.py .`, with NumPy, SciPy and Pillow installed, and ffmpeg for `sound.py`.

`main.gd` draws the classic graphics straight from that list. For light and full graphics, `stage_view.gd` draws the stages in layers:

1. It draws the scenery and the fighters into two off-screen pictures, and draws small pictures of the lights, the marks left on walls and the light shafts. Full graphics use the window's resolution, and light graphics use 640 by 360.
2. Shaders combine these on screen, from back to front: backdrop, glows, scenery, fighters, water, mist, light shafts and the final colours. Particles drift in between.
3. The HUD, menus and words come last, so no effect touches them.

Everything is 2D. The shaders work out depth, normals and materials from the pixel art. The `LOOKS` table at the top of `stage_view.gd` sets each stage's light, colours, water, plants and particles.

| File | Purpose |
| --- | --- |
| `shaders/backdrop.gdshader` | The painted background, in parallax layers |
| `shaders/surface.gdshader` | Light, shadow and materials of the scenery and fighters |
| `shaders/water.gdshader` | Waves and reflections on the ponds |
| `shaders/mist.gdshader` | Mist in front of the walls |
| `shaders/shafts.gdshader` and `add.gdshader` | Light shafts with shadows, and adding them to the picture |
| `shaders/grass.gdshader` and `wind.gdshaderinc` | Wind in the grass |
| `shaders/drift.gdshader` and `flake.gdshader` | Movement and look of the petals, leaves, embers and sparks |
| `shaders/finish.gdshader` | Bloom, tone mapping and colour grading |
| `shaders/title_*.gdshader` and `title.gdshaderinc` | The sky, city, ninja and logo of the title screen |
| `shaders/story_finish.gdshader` | Bloom, speed blur, colour and impact frames of the opening story |
| `shaders/scene.gdshaderinc` and `noise.gdshaderinc` | Code that the shaders share |
| `art/Living.png` | Lightning bolts, lanterns and their posts, cracks and rubble |
| `art/Storm.png` | The Oni King's arrows, fire, cutline and roar |
| `art/Undead.png`, `Haunt.png`, `Reborn.png` | The Undead King, his spells and graveyard, and his title card |
| `art/RoofsFar.png`, `RoofsMid.png`, `RoofsNear.png` | The three backdrop layers of Moonlit Roofs |
| `art/Grass.png`, `Flakes.png`, `Decals.png` | Tufts of grass, particles, and the crests, charms, burns and cracks on walls |

The bundled libraries let you open and run the project without compiling. After making C++ changes, close Godot, extract `native/godot-cpp-source.zip` inside `native` to create the `native/godot-cpp` folder (or set `GODOT_CPP` to a godot-cpp 4.5 checkout), then run one of these commands from `native` with SCons and the matching C++ toolchain installed.

- Windows x64 with Visual Studio Build Tools — `scons platform=windows target=template_release arch=x86_64`
- Linux x64 with GCC — `scons platform=linux target=template_release arch=x86_64`

To export for Windows, install the editor's matching export templates and use **Project > Export > Windows Desktop**. Keep the generated Godot DLL alongside the exported executable.
