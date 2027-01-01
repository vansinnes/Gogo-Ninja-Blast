#pragma once
#include "Sprites.h"
namespace blast
{
// Art for the ninja's sword draw and front flip, in art/Ninja.png.
// heroSheet is that texture's index in the ART list in main.gd.
inline constexpr int heroSheet = 6;
inline constexpr Tile Scabbard = {0,0,42,7}; // Its mouth is on the left.
inline constexpr Tile Fist = {44,0,8,8};
inline constexpr Tile Tuck = {0,12,36,36};
// Parts of the Sword tile: the blade starts after the handle and its guard.
inline constexpr int handleLength = 20, bladeLength = 38;
} // namespace blast
