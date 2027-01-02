#pragma once
#include "Sprites.h"
// Made by tools/draw_climb.py together with art/Climb.png, at twice the game's size.
namespace blast::climbing
{
// The texture's index in the ART list in main.gd.
inline constexpr int sheet = 10;
// Each stage has its own row of pieces, stageStep below the last.
inline constexpr int stageStep = 196;
inline constexpr float capOver = 6, footOver = 3, windowY = 28;
// Repeats from top to bottom. Its window is in the middle, windowY below the top.
inline constexpr Tile Wall = {0, 0, 128, 192};
// The side that can be climbed, for a wall on the left. Repeats from top to bottom.
inline constexpr Tile Edge = {132, 0, 28, 192};
// The roof. It stands out capOver on both sides.
inline constexpr Tile Cap = {164, 0, 152, 52};
// The sill below the wall. It stands out footOver on both sides.
inline constexpr Tile Foot = {320, 0, 140, 32};
// The way in below it. Its last row is the ground.
inline constexpr Tile Gate = {464, 0, 128, 160};
// Spikes on a wall on the left. Repeats from top to bottom.
inline constexpr Tile Thorns = {596, 0, 26, 96};
} // namespace blast::climbing
