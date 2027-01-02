#pragma once
#include "Sprites.h"
// Made by tools/draw_enemies.py together with art/Enemies.png. Change the drawings in tools/foes.
namespace blast
{
// That texture's index in the ART list in main.gd.
inline constexpr int foeSheet = 4;
// Frames of one move, side by side. Sizes are in art pixels, which are half a game unit. All face right.
struct Reel
{
    Tile art; // The first frame.
    int frames;
    int x, y; // Where each frame has the ground between the feet, or the middle of what flies.
};
inline constexpr Reel GuardIdle = {{0, 1003, 113, 97}, 6, 43, 95};
inline constexpr Reel GuardWalk = {{0, 1100, 116, 96}, 10, 42, 94};
inline constexpr Reel GuardReady = {{0, 655, 135, 132}, 4, 78, 130};
inline constexpr Reel GuardStrike = {{1318, 372, 146, 140}, 4, 38, 138};
inline constexpr Reel GuardTrail = {{0, 0, 228, 228}, 5, 114, 114};
inline constexpr Reel CasterIdle = {{840, 903, 78, 99}, 8, 39, 97};
inline constexpr Reel CasterReady = {{1160, 1100, 83, 96}, 4, 51, 94};
inline constexpr Reel CasterThrow = {{678, 1003, 78, 97}, 5, 29, 95};
inline constexpr Reel Shuriken = {{1600, 1291, 36, 36}, 1, 18, 18};
inline constexpr Reel WispFly = {{0, 1291, 110, 75}, 8, 59, 31};
inline constexpr Reel BruteIdle = {{0, 372, 131, 143}, 6, 62, 141};
inline constexpr Reel BruteWalk = {{0, 228, 132, 144}, 8, 61, 142};
inline constexpr Reel BruteAim = {{786, 372, 133, 142}, 4, 61, 140};
inline constexpr Reel BruteFire = {{1056, 228, 188, 144}, 5, 71, 142};
inline constexpr Reel DroneHover = {{0, 1196, 140, 95}, 8, 70, 61};
inline constexpr Reel DroneCharge = {{0, 903, 140, 100}, 6, 70, 65};
inline constexpr Reel DroneFire = {{1316, 787, 134, 103}, 3, 67, 71};
inline constexpr Reel Impact = {{880, 1291, 92, 60}, 4, 46, 30};
inline constexpr Reel RunnerIdle = {{0, 787, 113, 116}, 8, 71, 113};
inline constexpr Reel RunnerCrouch = {{904, 787, 103, 109}, 4, 63, 106};
inline constexpr Reel RunnerSpring = {{0, 515, 116, 140}, 3, 70, 132};
inline constexpr Reel RunnerGlide = {{540, 655, 123, 123}, 8, 75, 126};
inline constexpr Reel RunnerLand = {{1718, 787, 105, 101}, 3, 65, 98};
inline constexpr Reel CrowFly = {{1120, 1196, 112, 93}, 8, 62, 55};
inline constexpr Reel Rocket = {{1248, 1291, 88, 40}, 4, 44, 20};
inline constexpr Reel Burst = {{348, 515, 239, 138}, 7, 117, 69};
inline constexpr Reel Puff = {{1636, 1291, 28, 26}, 4, 14, 13};
} // namespace blast
