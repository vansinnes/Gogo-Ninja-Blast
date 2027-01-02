#pragma once
#include "Sprites.h"
namespace blast {
// The Oni King's title card, regions of art/Entrance.png. The sheet is drawn at twice the game's size.
// entranceSheet is that texture's index in the ART list in main.gd. Written by tools/draw_entrance.py.
inline constexpr int entranceSheet = 8;
inline constexpr Tile KingArt = {0, 0, 1282, 686};
inline constexpr Tile SkyArt = {0, 690, 1280, 720};
inline constexpr Tile EyesArt = {0, 1414, 1280, 360};
inline constexpr Tile EyeLeftArt = {1288, 596, 288, 224};
inline constexpr Tile EyeRightArt = {1580, 596, 288, 224};
inline constexpr Tile FlareArt = {1288, 0, 760, 592};
inline constexpr Tile KanjiOniArt = {1288, 824, 252, 258};
inline constexpr Tile KanjiKingArt = {1544, 824, 258, 249};
inline constexpr Tile NameArt = {1288, 1086, 446, 88};
// Where his eyes are in EyesArt, as fractions of the tile. The lit eyes and the flare are centred on these points.
inline constexpr float eyeLeftX = 0.4000f;
inline constexpr float eyeLeftY = 0.5611f;
inline constexpr float eyeRightX = 0.6000f;
inline constexpr float eyeRightY = 0.3361f;
}
