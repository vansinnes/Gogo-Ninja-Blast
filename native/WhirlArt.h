#pragma once
#include "Sprites.h"
// Made by tools/draw_tornado.py together with art/Tornado.png. The sheet is drawn at twice the game's size.
namespace blast
{
// whirlSheet is the texture's index in the ART list in main.gd. The half in front of the ninja comes after the one behind him.
inline constexpr int whirlSheet = 11, funnelFrames = 12, funnelColumns = 4;
inline constexpr Tile FunnelArt = {0, 0, 400, 330};
// Lightning that leaps out to the right and back to its left edge: a column for each arc, and a row for each stage as it dies.
inline constexpr Tile ArcArt = {0, 1980, 200, 280};
// Lightning that runs round the front of the funnel.
inline constexpr Tile CoilArt = {0, 2820, 320, 90};
// The shock ring at its start and end.
inline constexpr Tile ShockArt = {0, 2910, 400, 290};
inline constexpr int shocks = 4, arcs = 8, arcStages = 3, coils = 5;
} // namespace blast
