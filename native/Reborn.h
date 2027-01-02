#pragma once
#include "Sprites.h"
namespace blast {
// The undead Oni King's title card, regions of art/Reborn.png. The sheet is drawn at twice the game's size.
// rebornSheet is that texture's index in the ART list in main.gd. Written by tools/draw_reborn.py.
inline constexpr int rebornSheet = 14;
inline constexpr Tile DeadKingArt = {0, 0, 1282, 686};
inline constexpr Tile DeadSkyArt = {0, 690, 1280, 720};
inline constexpr Tile SkullArt = {0, 1414, 1280, 360};
inline constexpr Tile EyeFireArt = {1288, 596, 320, 300};
inline constexpr Tile DeadFlareArt = {1288, 0, 760, 592};
inline constexpr Tile KanjiFuArt = {1288, 910, 190, 200};
inline constexpr Tile KanjiShiArt = {1484, 910, 190, 200};
inline constexpr Tile KanjiOArt = {1680, 910, 190, 186};
inline constexpr Tile DeadNameArt = {1288, 1120, 569, 90};
// Where his eyes are in SkullArt, as fractions of the tile, and where the middle of an eye is in EyeFireArt.
inline constexpr float deadEyeX[] = {0.3000f, 0.6994f}, deadEyeY[] = {0.5733f, 0.3867f};
inline constexpr float fireEyeX = 150, fireEyeY = 200;
}
