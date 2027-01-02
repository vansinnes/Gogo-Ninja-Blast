#pragma once
#include "Sprites.h"
namespace blast
{
// Art for the Oni King's arrow storm and cutline, in art/Storm.png. The sheet is drawn at twice the game's size.
// stormSheet is that texture's index in the ART list in main.gd.
inline constexpr int stormSheet = 7;
inline constexpr Tile ArrowArt = {0, 0, 136, 32}; // Points right. Four frames, each arrowStep from the last, then one without fire.
inline constexpr Tile FlameArt = {0, 40, 44, 64}; // Six frames, each flameStep from the last.
inline constexpr Tile CutArt = {0, 112, 560, 72}; // Its front is on the right. Three frames, each cutStep below the last.
inline constexpr Tile RingArt = {600, 112, 192, 192};
inline constexpr int arrowStep = 140, flameStep = 48, cutStep = 76;
} // namespace blast
