#pragma once
namespace blast { struct Tile {int x,y,w,h;};
inline constexpr Tile White = {0,0,4,4};
inline constexpr Tile Alphabet = {6,0,672,9};
inline constexpr Tile LogoGOGO = {680,0,172,66};
inline constexpr Tile LogoNINJA = {854,0,333,117};
inline constexpr Tile LogoBLAST = {1189,0,321,96};
inline constexpr Tile Play = {1512,0,179,31};
inline constexpr Tile Select = {1693,0,179,31};
inline constexpr Tile Sub = {0,119,179,31};
inline constexpr Tile Focus = {181,119,179,31};
inline constexpr Tile Star = {362,119,21,21};
inline constexpr Tile Triangle = {385,119,13,13};
inline constexpr Tile Pad = {400,119,19,13};
inline constexpr Tile Audio = {421,119,15,13};
inline constexpr Tile Expand = {438,119,15,13};
inline constexpr Tile Heart = {455,119,15,15};
inline constexpr Tile Gem = {472,119,13,13};
inline constexpr Tile Leaf = {487,119,14,12};
inline constexpr Tile Glow = {503,119,64,64};
inline constexpr Tile Glint = {569,119,18,18};
inline constexpr Tile Hero = {589,119,500,48};
// Two idle frames, then two sneaking ones.
inline constexpr Tile HeroCrouch = {0,347,200,48};
inline constexpr Tile Guard = {1091,119,500,48};
inline constexpr Tile Caster = {0,185,500,48};
inline constexpr Tile Scarf = {502,185,148,19};
inline constexpr Tile Sword = {652,185,58,12};
inline constexpr Tile Arc = {712,185,148,148};
inline constexpr Tile Wisp = {862,185,144,36};
inline constexpr Tile Oni = {1008,185,90,94};
inline constexpr Tile Roof = {1100,185,96,160};
inline constexpr Tile Moss = {1198,185,96,160};
inline constexpr Tile Fort = {1296,185,96,160};
inline constexpr Tile Shrine = {1394,185,96,160};
inline constexpr Tile Lamp = {1492,185,40,85};
inline constexpr Tile Gate = {1534,185,120,113};
inline constexpr Tile Spikes = {1656,185,64,21};
}
