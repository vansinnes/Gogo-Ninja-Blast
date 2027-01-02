#pragma once
#include "Sprites.h"
// Moon Gate Temple art, regions of art/Temple.png.
namespace blast::temple
{
inline constexpr Tile Beam = {0, 1483, 192, 15};
inline constexpr Tile Bell = {0, 716, 231, 224};
inline constexpr Tile Cap = {519, 1359, 384, 30};
inline constexpr Tile Ema = {273, 1158, 245, 184};
inline constexpr Tile Fox = {0, 1158, 145, 197};
inline constexpr Tile Gallery = {522, 1158, 339, 174};
inline constexpr Tile Hall = {0, 409, 369, 303};
inline constexpr Tile House = {388, 1359, 119, 99};
inline constexpr Tile Leaves = {907, 1359, 51, 27};
inline constexpr Tile Maple = {761, 409, 339, 225};
inline constexpr Tile Shade = {511, 1359, 4, 64};
inline constexpr Tile Sky = {0, 0, 791, 405};
inline constexpr Tile Step = {962, 1359, 24, 18};
inline constexpr Tile Stone = {149, 1158, 120, 189};
inline constexpr Tile Torii = {235, 716, 280, 221};
inline constexpr Tile Trees = {0, 944, 1020, 210};
inline constexpr Tile Wall = {373, 409, 384, 240};
inline constexpr Tile Water = {0, 1359, 384, 120};
} // namespace blast::temple
namespace blast
{
// The sheet's index in the ART list in main.gd.
constexpr int templeSheet = 3;
} // namespace blast
