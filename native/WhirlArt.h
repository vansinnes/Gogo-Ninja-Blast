#pragma once
#include "Sprites.h"
// Made by tools/draw_tornado.py together with art/Tornado.png. The sheet is drawn at twice the game's size.
namespace blast
{
// whirlSheet is the texture's index in the ART list in main.gd. The half in front of the ninja comes after the one behind him.
inline constexpr int whirlSheet = 11, funnelFrames = 12, funnelColumns = 4;
inline constexpr Tile FunnelArt = {0, 0, 400, 330};
} // namespace blast
