#pragma once
#include "Sprites.h"
namespace blast
{
// Art for the living stages, in art/Living.png, painted by tools/draw_living.py at twice the game's size.
// livingSheet is that texture's index in the ART list in main.gd.
inline constexpr int livingSheet = 10;
inline constexpr Tile BoltArt = {0, 0, 128, 480};      // Four bolts, each boltStep from the last. They strike at the middle of the bottom edge.
inline constexpr Tile PostArt = {540, 0, 112, 208};    // A lantern post. Its arm points right, and its hook is at (100, 18).
inline constexpr Tile LanternArt = {660, 0, 56, 76};   // Four frames of a red lantern, each lanternStep from the last. It hangs from (28, 2).
inline constexpr Tile JadeLanternArt = {660, 80, 56, 76}; // The same in pale green.
inline constexpr Tile WreckArt = {660, 160, 96, 48};   // A broken lantern on the ground: three frames as it burns down, each wreckStep on.
inline constexpr Tile StrikeArt = {540, 212, 160, 112}; // Where a bolt lands, on the bottom edge: three frames, each strikeStep on.
inline constexpr Tile SparkArt = {540, 330, 64, 64};   // Crackling charge: six frames, each sparkStep on.
inline constexpr Tile RubbleArt = {540, 400, 40, 40};  // Eight pieces, each rubbleStep on, and a row for each of the first four stages.
inline constexpr Tile CrackArt = {0, 584, 256, 64};    // Cracks along the top of a roof, from few to many: three, each crackStep on.
inline constexpr int boltStep = 132, lanternStep = 60, wreckStep = 100, strikeStep = 164, sparkStep = 68,
                     rubbleStep = 44, crackStep = 264;
// The storm over a stage: a strike that is marked before it lands, and lightning far away that only lights the sky.
struct Sky
{
    // Time until a strike may be marked, then until the marked one lands. It lands at x on the roof of ledge plat.
    float next = 0, ttl = 0, x = 0, roof = 0;
    int plat = 0, art = 0;
    // Time until the next distant lightning, its place on the screen, and how many times it flickers.
    float far = 0, farX = 0;
    int flickers = 2;
    // Seconds since each of them.
    float age = 9, farAge = 9;
};
// A part of a roof that falls in when the ninja stands on it.
struct Weak
{
    float x, w;
    int plat;
    float age = 0; // since the ninja set it off, or 0 while it holds
};
constexpr int maxWeak = 16;
enum LanternState
{
    Hung,
    Falling,
    Burning, // and then the wreck it leaves
    Lost
};
struct Lantern
{
    // The hook, the length of rope below it, and how that swings. turn is 0 when it hangs straight down.
    float x, y, rope, turn, spin;
    int facing, state;
    // Whether cutting it pays. After a retry those behind the checkpoint do not, like the gems there.
    bool pays, gem;
    // Once it is cut: the middle of the lantern, then of the fire on the roof. age counts from the cut, then from the burst.
    float px, py, vx, vy, roll, whirl, age;
};
constexpr int maxLanterns = 32;
} // namespace blast
