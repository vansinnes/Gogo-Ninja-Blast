#pragma once
#include "Sprites.h"
namespace blast {
// What the undead Oni King calls up, regions of art/Haunt.png. The sheet is drawn at twice the game's size.
// undeadSheet and hauntSheet are the indices of art/Undead.png and art/Haunt.png in the ART list in main.gd.
// Written by tools/draw_haunt.py. Frames of GhostFire, SoulArt, LowWave, HighWave, PillarArt and GraveHand are a step apart.
inline constexpr int undeadSheet = 12, hauntSheet = 13;
inline constexpr Tile GhostFire = {0, 0, 88, 128};
inline constexpr Tile SoulArt = {0, 132, 112, 72};
inline constexpr Tile LowWave = {0, 208, 170, 84};
inline constexpr Tile HighWave = {530, 208, 120, 260};
inline constexpr Tile GhostRing = {910, 208, 192, 192};
inline constexpr Tile PillarArt = {1120, 0, 180, 640};
inline constexpr Tile GraveHand = {0, 472, 108, 210};
inline constexpr Tile Grave0 = {350, 472, 92, 135};
inline constexpr Tile Grave1 = {450, 472, 92, 125};
inline constexpr Tile Grave2 = {550, 472, 92, 125};
inline constexpr Tile Grave3 = {650, 472, 92, 135};
inline constexpr Tile GiantSkull = {0, 700, 553, 614};
inline constexpr Tile GiantJaw = {560, 700, 409, 292};
inline constexpr Tile GiantChest = {980, 720, 960, 360};
inline constexpr Tile GiantHand = {980, 1090, 688, 300};
inline constexpr int fireStep = 92, soulStep = 116, lowStep = 174, highStep = 124, pillarStep = 184, graveStep = 112;
}
