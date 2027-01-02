#pragma once
#include "Sprites.h"
namespace blast
{
// First frame of each strip in art/Enemies.png. Frames sit side by side.
// foeSheet is that texture's index in the ART list in main.gd.
inline constexpr int foeSheet = 4;
inline constexpr Tile BruteArt = {0,0,78,72};
inline constexpr Tile DroneArt = {0,74,68,43};
inline constexpr Tile RunnerArt = {342,74,74,80};
inline constexpr Tile RocketArt = {0,156,42,19};
inline constexpr Tile BurstArt = {86,156,91,43};
inline constexpr Tile CrowArt = {242,156,58,43};
inline constexpr Tile PuffArt = {179,156,13,12};
inline constexpr Tile ImpactArt = {194,156,45,29};
} // namespace blast
