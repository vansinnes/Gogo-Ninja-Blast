#pragma once
#include "Sprites.h"
#include "Living.h"
namespace blast
{
#ifdef __wasm__
extern "C" float sinf(float), cosf(float), atan2f(float, float);
inline float sine(float v)
{
    return sinf(v);
}
inline float cosine(float v)
{
    return cosf(v);
}
inline float angle(float y, float x)
{
    return atan2f(y, x);
}
#else
inline float sine(float v)
{
    return std::sin(v);
}
inline float cosine(float v)
{
    return std::cos(v);
}
inline float angle(float y, float x)
{
    return std::atan2(y, x);
}
inline float root(float v)
{
    return std::sqrt(v);
}
#endif
constexpr int bossLife = 42;
constexpr float pi = 3.14159265f, dt = 1.f / 120;
inline float mag(float x)
{
    return x < 0 ? -x : x;
}
inline float low(float a, float b)
{
    return a < b ? a : b;
}
inline float high(float a, float b)
{
    return a > b ? a : b;
}
inline float bound(float x, float a, float b)
{
    return low(b, high(a, x));
}
inline int sign(float x)
{
    return x < 0 ? -1 : 1;
}
inline int rounded(float x)
{
    return int(x + 4096.5f) - 4096;
}
enum Key
{
    Left = 1,
    Right = 2,
    Jump = 4,
    Cut = 8,
    Dodge = 16,
    Confirm = 32,
    Back = 64,
    Mute = 128,
    Help = 256,
    Restart = 512,
    Full = 1024,
    Up = 2048,
    Down = 4096,
    Dev = 8192,
    Ultimate = 16384
};
// What the player holds, for the names of the buttons on screen.
enum Pad
{
    NoPad,
    XboxPad,
    PlayStationPad,
    NintendoPad
};
enum Mode
{
    Title,
    Instructions,
    Running,
    Paused,
    Dead,
    Cleared,
    Won,
    Scores // the list of high scores, which score_view.gd runs
};
enum Cue
{
    Leap,
    Swipe,
    Dash,
    Clash,
    Hurt,
    Collect,
    Checkpoint,
    EnemyShot,
    Warning,
    Clear,
    Death,
    Menu,
    Roar,
    Loose,
    Rainfall,
    Moonsplit,
    Stomp,
    Omen,
    Eyes,
    NameSlam,
    Thunder,
    Creak,
    Collapse,
    Snip,
    Ignite,
    Scrape,
    Kick,
    Tornado,
    Ready,
    KingFalls,
    KingRises,
    DeadRoar,
    Claws,
    SoulCry,
    Vanish,
    Reap,
    GiantWakes,
    GiantSlams,
    GhostFlood,
    KingPasses,
    Count
};
enum Kind
{
    Patrol = 1,
    Thrower,
    Flyer,
    Demon,
    Brute,
    Drone,
    Runner
};
enum Stage
{
    Roofs,
    MoonGate,
    JadeFalls,
    EmberKeep,
    EclipseShrine
};
// Waves of the arrow storm, the time between them, and how long all of it takes. A wave is marked only once the last
// has landed, so there is never more than one set of warnings.
inline int stormWaves(bool fast)
{
    return fast ? 4 : 3;
}
inline float stormGap(bool fast)
{
    return fast ? 1.12f : 1.25f;
}
inline bool hovers(int kind)
{
    return kind == Flyer || kind == Drone;
}
inline int toughness(int kind)
{
    return kind == Demon ? bossLife : kind == Brute ? 5 : kind == Patrol || kind == Drone || kind == Runner ? 2 : 1;
}
// The Oni King's attacks. He repeats the calm ones in this order until he rages.
enum Assault
{
    Volley,
    Upslash,
    Rush,
    Storm,
    Assaults,
    Cutline = Assaults
};
inline constexpr Assault rageOrder[] = {Cutline, Rush, Storm, Cutline, Volley, Upslash};
// He rages from 30% of his health down. The roar keeps him from harm, so the cutline always follows it.
constexpr int rageLife = bossLife * 3 / 10;
constexpr float roarTime = 1.2f;
// The cutline is one cut across the whole arena, at the waist of a ninja who stands. He gathers for
// cutLead, settles its height cutLock before it, and its front then runs outwards on both sides.
constexpr float cutLead = 1.35f, cutLock = .42f, cutTime = .85f, cutSpeed = 1050, waist = 29;
// The arrow storm comes in waves. Each wave marks lanes, one of them at the ninja, and its first arrow
// strikes rainLead later. rainHalf is how far arrows stray from the middle of their lane.
constexpr float rainLead = .9f, rainSpread = .22f, rainSpeed = 640, rainHalf = 18, laneGap = 136, rainTilt = .24f;
constexpr float emberTime = 1.f;
inline float stormTime(bool fast)
{
    return (stormWaves(fast) - 1) * stormGap(fast) + rainLead + rainSpread;
}
// Seconds the Oni King is helpless after a charge, and the ninja after being caught by his landing.
constexpr float stunTime = 2;
// Where he stands when the fight starts, as a part of the arena's width.
constexpr float kingPlace = .78f;
// After landing the ground shakes for quakeTime, and only the first quakeHit of it can stun.
constexpr float quakeTime = .6f, quakeHit = .12f, leapTime = .78f, volleyGap = .45f, upslashTime = .34f;
constexpr float glide = 1.05f, charge = .85f;
// How long a fox thrower follows through, and a kite runner recovers from landing. Both only change the picture.
constexpr float throwTime = .3f, touchdown = .15f;
// A rocket that is cut or hits the ninja blows up wider than the sword reaches, so cutting one is never safe.
// One that hits a wall or the ground makes the smaller blast, so ducking under it stays safe.
constexpr float impactBlast = 40, wideBlast = 100;
// Shots fly at head height, which is above the top of a crouching ninja.
constexpr float headHeight = 34, sneakSpeed = 88;
constexpr float flySpeed = 200;
// Crows come from either side for as long as a stage lasts, except at the shrine. A sign shows for at least crowWarning, and a crow stops
// steering crowLock before it reaches the ninja. Head-high ones pass over a crouch, low ones have to be jumped or cut.
constexpr float crowWarning = .85f, crowLock = .42f, crowHigh = 39, crowLow = 13;
// How far ahead a crow looks for buildings, and the least distance it gives the ninja to see it coming.
constexpr float crowSight = 70, crowNotice = 260;
// Each slash pulls the sword out for pullTime and whips it overhead until cutStart. The cut fills the rest of
// slashTime, and only the cut hits. slashRest has to pass before the next slash, however fast the button is pressed.
// The sword is back on his back by then while the button is held, and after the longer sheatheTime otherwise.
constexpr float slashTime = .18f, slashRest = .2f, pullTime = .025f, cutStart = .04f, sheatheTime = .25f;
constexpr float landTime = .13f;
constexpr int scarfPoints = 13;
constexpr float flipTime = .6f;
constexpr int flipTurns = 2;
// Walls. The sides of every building, and of the towers below, are solid. In the air the ninja grips one that he moves
// into: he hangs on his blade for hangTime, and then slides down with it in the wall. He never gains height on a wall, so
// while he still rises faster than gripSpeed he only brushes it, and grips it at the top of his jump. Jump kicks him off
// to the other side, also from a wall that he brushes slower than brushSpeed.
// A wall pays only once: until he reaches another wall or stands, he cannot hang on it again, and each kick is weaker.
constexpr float bodyHalf = 10, bodyTall = 40, brushSpeed = 240, gripSpeed = 40, hangTime = .2f, slideSpeed = 64, slipSpeed = 260;
constexpr float kickSpeed = 240, kickLift = 390, kickLoss = 95, kickLock = .15f, wallGrace = .1f;
// How far below the top of a wall his hands still reach it, and pull him up.
constexpr float vaultReach = 14;
// How high above his feet his blade enters the wall while he slides.
constexpr float bladeHeight = 44;
// The ultimate. Every kill fills one of furyFull parts of the gauge. Right click spends a full one on a tornado that
// lasts whirlTime. It hits everything around the ninja every whirlGap, and each hit does whirlHarm, where a slash does 1.
// It reaches whirlReach to both sides, whirlTall up from his feet and whirlDeep below them. Nothing harms him in it, nor
// for whirlGrace after it. He can walk, but he cannot jump, dash or hold on to walls.
constexpr int furyFull = 8;
constexpr float whirlTime = 2, whirlGap = .2f, whirlHarm = 1.5f, whirlGrace = .4f;
constexpr float whirlReach = 120, whirlTall = 150, whirlDeep = 22, whirlFall = 260;
// The Oni King's second life, in Undead.h. He has undeadLife then, and from direLife down he also calls the giant.
constexpr int undeadLife = 50, direLife = undeadLife * 2 / 5;
// His spells, which he repeats in the order of hauntOrder, and later of direOrder.
enum Spell
{
    GraveHands,
    GhostStep,
    Reaping,
    SoulFlock,
    GiantDead
};
inline constexpr Spell hauntOrder[] = {GraveHands, GhostStep, Reaping, SoulFlock};
inline constexpr Spell direOrder[] = {GiantDead, GhostStep, SoulFlock, Reaping, GraveHands};
struct Strip
{
    int gap, y, width, enemy, extra = 0;
};
// Enemy numbers follow Kind. Each map has every kind but Demon, at least once before its first checkpoint.
// Brutes need a ledge about 130 wide.
// Extra 1 = spikes, 2 = checkpoint, 3 = floating ledge, 4 = spikes + flier,
// 5 = stone stairs from the previous height to y, 6 = pond pedestal. Stairs are joined with gap 0.
inline constexpr Strip City[] = {
    {0, 268, 380, 1},     {85, 224, 190, 3},     {89, 270, 190, 1},     {92, 211, 125, 6, 3},
    {102, 173, 215, 7},   {123, 235, 250, 2, 1}, {105, 284, 195, 5},    {131, 230, 170, 0, 2},
    {86, 176, 180, 2},    {128, 239, 130, 6, 3},
    // The first shaft.
    {104, 250, 340, 0},   {0, 20, 300, 0, 2},    {96, 104, 220, 1},     {104, 186, 190, 3},
    {105, 281, 270, 7, 1}, {140, 214, 185, 3},
    {112, 262, 230, 1},   {126, 196, 130, 2, 3}, {118, 248, 215, 5},    {122, 186, 185, 6},
    {108, 244, 180, 0, 2}, {130, 202, 180, 2},   {136, 168, 130, 3, 3}, {126, 247, 205, 5},
    {104, 201, 180, 2},
    // Two shafts, one above the other.
    {104, 258, 340, 0},   {0, 36, 350, 0},       {0, -190, 340, 0, 2},
    {110, -96, 230, 3},   {110, 8, 220, 5},      {112, 120, 200, 2},
    {128, 264, 260, 7, 1}, {116, 204, 175, 3},   {120, 250, 220, 1},
    {112, 190, 130, 6, 3}, {140, 264, 360, 1}};
inline constexpr Strip Temple[] = {
    {0, 250, 420, 1},     {0, 274, 48, 0, 5},   {0, 274, 372, 2},     {104, 240, 72, 0, 6},
    {96, 214, 72, 0, 6},  {104, 246, 340, 5},   {0, 198, 96, 0, 5},   {0, 198, 250, 2},
    {118, 158, 84, 6, 3}, {104, 124, 84, 3, 3}, {128, 186, 264, 7},   {0, 234, 96, 0, 5},
    {0, 234, 250, 0, 2},
    // The first shaft.
    {100, 246, 320, 0},   {0, 10, 300, 1},      {104, 100, 220, 2},   {100, 216, 170, 0},
    {110, 262, 72, 0, 6}, {100, 226, 72, 3, 6}, {108, 256, 320, 1, 1},
    {0, 208, 96, 0, 5},   {0, 208, 210, 5},
    // The high shaft.
    {110, 250, 330, 0},   {0, -130, 330, 0, 2}, {108, -36, 240, 7},   {108, 64, 200, 1},
    {120, 168, 84, 6, 3}, {112, 200, 84, 0, 3},
    {116, 286, 220, 7},   {0, 262, 48, 0, 5},   {0, 262, 470, 1}};
inline constexpr Strip Falls[] = {
    {0, 261, 218, 1}, {113, 188, 109, 3, 3}, {151, 247, 191, 2, 1}, {134, 166, 107, 7}, {149, 216, 96, 6, 3},
    {128, 278, 132, 5}, {113, 198, 104, 1, 3}, {275, 161, 120, 0, 2}, {152, 242, 196, 2, 4},
    {165, 192, 98, 1, 3}, {140, 250, 290, 0}, {0, -40, 240, 0, 2}, {115, 56, 140, 2}, {140, 150, 110, 3, 3},
    {165, 253, 110, 2}, {129, 169, 94, 6, 3}, {153, 218, 195, 7, 1}, {125, 275, 116, 2}, {162, 207, 100, 3, 3},
    {145, 256, 296, 0}, {0, 30, 290, 0}, {0, -200, 240, 0, 2}, {125, -96, 140, 7}, {145, 14, 110, 1, 3},
    {285, 168, 105, 1}, {126, 255, 194, 5, 4}, {142, 191, 260, 1}};
inline constexpr Strip Keep[] = {
    {0, 266, 205, 1}, {148, 182, 93, 2}, {178, 233, 92, 6, 3}, {133, 159, 94, 7}, {168, 250, 195, 5, 4},
    {168, 199, 88, 1, 3}, {325, 269, 116, 2}, {147, 177, 89, 3, 3}, {158, 221, 122, 0, 2}, {178, 160, 91, 2},
    {160, 250, 300, 0}, {0, -50, 250, 0, 2}, {150, 48, 150, 1}, {165, 142, 96, 3, 3}, {210, 254, 182, 7, 4},
    {169, 174, 88, 3, 3}, {186, 232, 92, 2}, {161, 166, 88, 1, 3}, {162, 278, 195, 2, 4}, {186, 193, 98, 0, 2},
    {290, 151, 87, 2, 3}, {317, 235, 90, 6, 3}, {147, 151, 88, 7}, {170, 262, 312, 0}, {0, -190, 280, 0, 2},
    {165, -88, 150, 2}, {170, 8, 96, 1, 3}, {170, 112, 160, 5}, {199, 264, 191, 2, 4}, {224, 172, 90, 3, 3},
    {324, 227, 260, 5}};
inline constexpr const char *names[] = {"MOONLIT ROOFS", "MOON GATE TEMPLE", "JADE FALLS", "EMBER KEEP",
                                        "ECLIPSE SHRINE"};
// The hidden dev menu: three switches, then one row for each stage.
enum DevRow
{
    GodRow,
    FlyRow,
    MusicRow,
    LevelRow
};
constexpr int levels = int(sizeof names / sizeof *names);
// The row after the levels goes straight to the undead king.
constexpr int devRows = LevelRow + levels + 1;
constexpr float devX = 222, devW = 196, devH = 20;
// When ghosts start to rise in the scene between his two lives.
constexpr float wispsAt = 1.25f;
// The title menu. title_view.gd draws it, and has the same numbers.
enum TitleRow
{
    PlayRow,
    ScoresRow,
    ControlsRow,
    GraphicsRow,
    QuitRow,
    titleRows
};
constexpr float titleX = 34, titleY = 212, titleW = 226, titlePitch = 24;
// What the menus ask of Godot, which carries it out.
enum Request
{
    NoRequest,
    NextGraphics,
    PreviousGraphics,
    Quit
};
inline float devRowY(int row)
{
    return row < LevelRow ? 80.f + row * 22 : 170.f + (row - LevelRow) * 22;
}
struct Platform
{
    float x, y, w;
    int type;
    float origin = 0, timer = 0;
    // Towers have type 7. They end at bottom, and stand on strip base. See Climb.h.
    float bottom = 1000;
    int base = -1;
    // Walkable height at px. Stairs climb from origin to y, everything else is level.
    float top(float px) const
    {
        return type == 5 ? origin + (y - origin) * bound((px - x) / w, 0, 1) : y;
    }
};
struct Enemy
{
    int kind;
    float hp;
    int platform;
    float x, y, base, clock;
    int dir = -1, lastHit = -1;
    float flash = 0, attack = 0, target = 0, vault = 0, launch = 0;
    int pattern = 0;
    float stun = 0, wait = 0;
    float drop = 0; // seconds since the roof went from under him
    float scorch = 0; // until fire can hurt it again
};
struct Shot
{
    float x, y, vx, vy, ttl;
    bool rocket = false;
};
// A crow that flies across the screen. It waits beyond the edge until wait runs out, with a warning shown there.
struct Crow
{
    float x, y, vy, wait, height;
    int dir;
    bool live, locked;
};
// Lightning from the tornado to something it hit.
struct Zap
{
    float x, y, ttl;
    int art;
    float power;
};
struct Blast
{
    float x, y, ttl, radius;
};
struct Mote
{
    float x, y, vx, vy, ttl;
    int color;
};
struct Mark
{
    float x, y, size, born;
    int kind;
};
// A burning arrow of the storm. ttl runs down to 0 when it strikes the floor at x, and on while it burns there.
struct Arrow
{
    float x, tilt, ttl;
};
struct Lane
{
    float x, tilt, ttl;
};
// A hand that bursts out of a grave at x. ttl runs down to 0 when it does, and on while it is there.
struct Grave
{
    float x, y, ttl;
};
// A ghost that hunts the ninja. It circles the king until wait runs out.
struct Soul
{
    float x, y, vx, vy, ttl, wait;
};
// A wave that his blade sends out, over the ground or above the head of a crouching ninja.
struct Scythe
{
    float x;
    int dir;
    bool tall, live;
};
struct Jewel
{
    float x, y;
    bool taken;
};
struct Quad
{
    float x, y, w, h, rotation, alpha;
    int tx, ty, tw, th, color, sheet;
};
struct Reel;
constexpr int maxPlats = 64, maxEnemies = 72, maxGems = 200;
struct Run
{
    Mode mode = Title, prev = Title;
    int pad = NoPad, pauseRow = 0;
    // Where the right stick points, or zero while it is at rest.
    float stickX = 0, stickY = 0;
    int stage = 0, choice = 0, held = 0, pressed = 0, queued = 0;
    long long sounds = 0; // one bit for each Cue
    bool muted = false, fullscreen = false;
    float mx = 320, my = 180, lastMx = -1, lastMy = -1, acc = 0, time = 0, world = 0, elapsed = 0;
    Platform plats[maxPlats]; // np strips, and then nt towers
    Enemy enemies[maxEnemies];
    Shot shots[100]{};
    Blast blasts[12]{};
    Crow crows[4]{};
    float flock = 0; // until the next crow
    Mote sparks[180]{};
    Jewel gems[maxGems];
    int np = 0, nt = 0, ne = 0, ng = 0, shotId = 0, blastId = 0, sparkId = 0, seed = 123;
    int score = 0, stash = 0, deaths = 0, kills = 0, save = 0, saveKills = 0, saveStash = 0,
        saveScore = 0;
    float x = 0, y = 0, vx = 0, vy = 0, cam = 0, end = 0, aim = 0, swingAim = 0;
    float coy = 0, buffer = 0, swordBuffer = 0, dashBuffer = 0, slash = 0, lock = 0, dash = 0, cool = 0,
          iframe = 0, shake = 0, stop = 0, banner = 0, delay = 0;
    // daze is the ninja's stun. quake is the landing shock, centred on quakeX.
    float daze = 0, quake = 0, quakeX = 0;
    Arrow arrows[240]{};
    Lane lanes[28]{};
    int arrowId = 0, laneId = 0;
    // roar is the time left of the Oni King's roar. level is the ledge that the ninja last stood on, which
    // sets cutY, the height of the cutline. cutR is how far its front is from cutX. gloom darkens the sky.
    bool enraged = false;
    // entrance is how long the Oni King's entrance has played, or 0 when it does not.
    float entrance = 0;
    // undead is whether he has risen from the dead, and risen whether a retry starts there. rebirth and passing are how long
    // those scenes have played. haunt is how green the night has turned, and dire whether he calls the giant.
    bool undead = false, risen = false, dire = false;
    float rebirth = 0, passing = 0, haunt = 0;
    // His spell, its age, how many parts of it are done, and where the giant's hand comes down.
    Spell spell = GraveHands;
    float spellAge = 0, slamX = 0, kingGlide = 0;
    int parts = 0;
    bool tall = false;
    Grave graves[24]{};
    Soul souls[10]{};
    Scythe scythes[12]{};
    int graveId = 0, scytheId = 0;
    float roar = 0, level = 0, cutX = 0, cutY = 0, cutR = 0, cutAge = 9, gloom = 0;
    // sheathed goes from 0 when a slash ends to 1 when the sword is back in its scabbard.
    // flip is the time left of a double jump's front flips, and flipDir the way he faced when it started.
    float sheathed = 1, flip = 0;
    int flipDir = 1, slashDir = 1;
    // fury is how full the gauge of the ultimate is, and whirl the time left of its tornado. whirlBeat is the time until
    // it strikes again, and furyGlow how long the word that it is ready still shows.
    int fury = 0, saveFury = 0;
    float whirl = 0, whirlBeat = 0, furyBuffer = 0, furyGlow = 0;
    // Its lightning strikes whatever it hits. discharge is the time since the last of it ran out of him, at dischargeX.
    Zap zaps[10]{};
    int zapId = 0;
    bool whirlFlash = false; // whether it lights the sky
    float discharge = 9, dischargeX = 0, dischargeY = 0;
    // landed is the time left of his landing pose.
    float landed = 0;
    // The tails of his scarf, in the world, and the knot they hang from, measured from between his feet.
    struct Link
    {
        float x, y, vx, vy;
    };
    Link scarf[2][scarfPoints]{};
    float knotX = 0, knotY = 0;
    struct Look
    {
        int frame, side;
        float spin;
        bool armed, stuck; // stuck: his blade is in the wall he holds on to
    };
    int floorId = -1, face = 1, swings = 0, dashDir = 1, air = 1;
    bool airDash = true, clickBlocked = false, crouch = false;
    // The dev menu freezes the game while it is open. Its switches stay as they are when it closes.
    bool devOpen = false, god = false, fly = false, quiet = false;
    int devRow = 0, safeFloor = 0, request = NoRequest;
    Quad list[3200];
    // Quads before worldQuad are the backdrop, those up to actorQuad the scenery, those up to hudQuad
    // everything that moves, and the rest lie over the scene.
    int count = 0, worldQuad = 0, actorQuad = 0, hudQuad = 0;
    // When the renderer draws its own water, mist and drifting motes, those are left out of the list.
    bool layered = false;
    // The camera's speed, the camera's rise when the ninja jumps high, and how fast that changes.
    float camSpeed = 0, lift = 0, liftSpeed = 0, jolt = 0;
    // Burn marks and cracks left by the fight.
    // Walls (Climb.h). wallSide is the side of a wall that he touches, and grip whether he holds on to it. hang is the
    // time left that he can hang on it, wallKey tells it from others, and kicks counts his kicks off it. After a kick he
    // cannot steer for kickTime. hold is how long he can still kick off the wall at holdSide after letting go.
    int wallSide = 0, wallKey = 0, kicks = 0, kickDir = 1, holdSide = 0;
    bool grip = false, leapt = false;
    float hang = 0, kickTime = 0, hold = 0, wallTime = 0, scrape = 0;
    // The height he last stood or held on at, and how far the camera has settled on the shaft around shaftX.
    float perch = 0, perchSpeed = 0, perchGoal = 0, steady = 0, shaftX = 0;
    Mark marks[16]{};
    int markId = 0;
    // The living stages: lightning (Lightning.h), roofs that collapse (Crumble.h) and lanterns (Lanterns.h).
    Sky sky;
    Weak weak[maxWeak]{};
    Lantern lanterns[maxLanterns]{};
    int nw = 0, nl = 0;
    float random()
    {
        seed = int((unsigned(seed) * 1664525u + 1013904223u) & 0x7fffffffu);
        return float(seed % 4096) / 4096;
    }
    void sound(int s)
    {
        if (!muted)
            sounds |= 1LL << s;
    }
    void mark(float a, float b, float size, int kind)
    {
        marks[markId++ % 16] = {a, b, size, world, kind};
    }
    void burst(float a, float b, int n, int color, float speed = 120)
    {
        while (n--)
        {
            float t = random() * pi * 2, v = (.3f + random()) * speed;
            sparks[sparkId++ % 180] = {a, b, cosine(t) * v, sine(t) * v - 40, .15f + random() * .23f, color};
        }
    }
    void enemy(int kind, int i, float pos)
    {
        auto q = plats[i];
        float a = q.x + pos * q.w, b = q.y - (hovers(kind) ? 76 : 0);
        enemies[ne++] = {kind,
                         float(toughness(kind)),
                         i,
                         a,
                         b,
                         b,
                         kind == Demon ? 1.7f : kind > Demon ? 1.4f : .8f};
    }
    // The temple shares the roofs' tuning, so the later stages keep their original difficulty.
    int tier() const
    {
        return stage > MoonGate ? stage - 1 : 0;
    }
    void load(int num, bool retry = false)
    {
        if (!retry)
        {
            save = 0;
            saveKills = kills;
            saveStash = stash;
            saveScore = score;
            saveFury = fury;
            risen = false;
        }
        stage = num;
        mode = Running;
        np = ne = ng = nt = 0;
        world = cam = acc = camSpeed = lift = liftSpeed = jolt = 0;
        for (auto &q : marks)
            q.size = 0;
        kills = saveKills;
        stash = saveStash;
        score = saveScore;
        fury = saveFury;
        whirl = furyBuffer = furyGlow = 0;
        discharge = 9;
        for (auto &q : zaps)
            q.ttl = 0;
        for (auto &q : shots)
            q.ttl = 0;
        for (auto &q : sparks)
            q.ttl = 0;
        for (auto &q : blasts)
            q.ttl = 0;
        for (auto &q : arrows)
            q.ttl = -9;
        for (auto &q : lanes)
            q.ttl = 0;
        enraged = false;
        entrance = 0;
        roar = cutR = gloom = 0;
        cutAge = 9;
        for (auto &q : crows)
            q.live = false;
        flock = 3 + random() * 3;
        if (stage == EclipseShrine)
        {
            plats[np++] = {0, 289, 640, 0};
            plats[np++] = {60, 195, 108, 3};
            plats[np++] = {472, 195, 108, 3};
            enemy(Demon, 0, kingPlace);
            end = 640;
            raiseDead();
        }
        else
        {
            constexpr const Strip *maps[] = {City, Temple, Falls, Keep};
            constexpr int lengths[] = {
                int(sizeof City / sizeof(Strip)), int(sizeof Temple / sizeof(Strip)),
                int(sizeof Falls / sizeof(Strip)), int(sizeof Keep / sizeof(Strip))};
            const Strip *seq = maps[stage];
            int n = lengths[stage];
            end = 0;
            for (int i = 0; i < n; ++i)
            {
                Strip v = seq[i];
                end += v.gap;
                plats[np++] = {end, float(v.y), float(v.width), v.extra,
                               float(v.extra == 5 ? seq[i - 1].y : v.y)};
                if (i >= save)
                {
                    stockShaft(i);
                    if (v.enemy)
                        enemy(v.enemy, i, i == 0 ? .79f : i == n - 1 ? .37f : .68f);
                    if (v.extra == 4)
                        enemy(Flyer, i, .24f);
                    if (v.extra == 5)
                    {
                        for (int k = 1; k <= 3; ++k)
                        {
                            float gx = end + v.width * k * .25f;
                            gems[ng++] = {gx, plats[i].top(gx) - 32, false};
                        }
                    }
                    else if (i > save && v.gap)
                    {
                        float top = low(plats[i - 1].y, float(v.y));
                        for (int k = 1; k <= 3; ++k)
                            gems[ng++] = {end - v.gap * k * .25f, top - (k == 2 ? 54 : 39.f), false};
                    }
                }
                end += v.width;
            }
        }
        setTowers();
        setSky();
        setCrumble();
        setLanterns();
        auto q = plats[save];
        x = q.x + (save ? 40 : 76);
        y = q.y;
        floorId = safeFloor = save;
        level = y;
        cam = bound(x - 185, 0, end - 640);
        wallSide = wallKey = kicks = 0;
        grip = leapt = false;
        hang = kickTime = hold = scrape = steady = 0;
        look(true);
        air = face = 1;
        airDash = true;
        crouch = false;
        vx = vy = coy = buffer = swordBuffer = dashBuffer = slash = lock = dash = cool = shake = stop = delay = 0;
        daze = quake = flip = landed = 0;
        hangScarf();
        sheathed = 1;
        // Guards can stand close to where a stage starts, so the ninja begins with a moment of safety.
        iframe = 1.5f;
        banner = 1.65f;
        aim = swingAim = 0;
        clickBlocked = (held & Cut) != 0;
        if (stage == EclipseShrine && !retry)
            beginEntrance();
    }
    void start(int first = 0)
    {
        deaths = kills = score = stash = fury = 0;
        elapsed = 0;
        // Every game gets its own run of chances.
        seed ^= int(time * 1000);
        load(first);
        sound(Menu);
    }
    // The title screen is up, or the controls or high scores over it.
    bool onTitle() const
    {
        return mode == Title || ((mode == Instructions || mode == Scores) && prev == Title);
    }
    bool inside(float a, float b, float w, float h) const
    {
        return mx >= a && mx < a + w && my >= b && my < b + h;
    }
    void devMenu()
    {
        const bool click = (pressed & Cut) != 0;
        int over = -1;
        for (int i = 0; i < devRows; ++i)
            if (inside(devX, devRowY(i), devW, devH))
                over = i;
        if (over >= 0 && (click || mx != lastMx || my != lastMy))
            devRow = over;
        lastMx = mx;
        lastMy = my;
        if (click)
            clickBlocked = true;
        if (pressed & (Dev | Back))
        {
            devOpen = false;
            sound(Menu);
        }
        else if (pressed & (Up | Down))
        {
            devRow = (devRow + (pressed & Up ? devRows - 1 : 1)) % devRows;
            sound(Menu);
        }
        else if ((pressed & Confirm) || (click && over >= 0))
        {
            if (devRow == GodRow)
                god = !god;
            else if (devRow == FlyRow)
                fly = !fly;
            else if (devRow == MusicRow)
                quiet = !quiet;
            else
            {
                devOpen = false;
                start(low(devRow - LevelRow, EclipseShrine));
                if (devRow == LevelRow + levels)
                {
                    risen = true;
                    load(EclipseShrine, true);
                }
                return;
            }
            sound(Menu);
        }
    }
    void menu()
    {
        bool click = (pressed & Cut) != 0, ok = (pressed & Confirm) != 0;
        // The two corner buttons are not on screen during the entrance.
        const bool corner = click && !((entrance > 0 || rebirth > 0) && mode == Running);
        if ((pressed & Mute) || (corner && inside(564, 10, 29, 25)))
        {
            muted = !muted;
            sound(Menu);
            if (click)
            {
                pressed &= ~Cut;
                clickBlocked = true;
            }
            return;
        }
        if ((pressed & Full) || (corner && inside(599, 10, 29, 25)))
        {
            fullscreen = true;
            if (click)
            {
                pressed &= ~Cut;
                clickBlocked = true;
            }
            return;
        }
        if (devOpen)
        {
            devMenu();
            return;
        }
        if (pressed & Dev)
        {
            devOpen = true;
            sound(Menu);
            return;
        }
        if (mode == Title)
        {
            int over = -1;
            for (int i = 0; i < titleRows; ++i)
                if (inside(titleX, titleY + i * titlePitch, titleW, titlePitch))
                    over = i;
            if (over >= 0 && (click || mx != lastMx || my != lastMy))
                choice = over;
            lastMx = mx;
            lastMy = my;
            if (pressed & (Up | Down))
            {
                choice = (choice + (pressed & Up ? titleRows - 1 : 1)) % titleRows;
                sound(Menu);
                return;
            }
            const bool pick = ok || (pressed & Jump) || (click && over >= 0);
            if (choice == GraphicsRow && (pick || (pressed & (Left | Right))))
            {
                request = pressed & Left ? PreviousGraphics : NextGraphics;
                sound(Menu);
            }
            else if ((pressed & Help) || (pick && choice == ControlsRow))
            {
                prev = Title;
                mode = Instructions;
                sound(Menu);
            }
            else if (pick && choice == ScoresRow)
            {
                prev = Title;
                mode = Scores;
                sound(Menu);
            }
            else if (pick && choice == QuitRow)
                request = Quit;
            else if (pick)
                start();
        }
        else if (mode == Scores)
        {
            // score_view.gd takes the name and calls closeScores().
        }
        else if (mode == Instructions)
        {
            if (click || ok || (pressed & (Help | Back | Jump)))
            {
                mode = prev;
                sound(Menu);
                clickBlocked = click;
            }
        }
        else if (mode == Running)
        {
            if (pressed & Back)
            {
                mode = Paused;
                pauseRow = 0;
                sound(Menu);
            }
            else if (pressed & Help)
            {
                prev = Paused;
                pauseRow = 0;
                mode = Instructions;
            }
        }
        else if (mode == Paused)
        {
            if (mx != lastMx || my != lastMy)
                for (int i = 0; i < 3; ++i)
                    if (inside(230, 151.f + i * 36, 180, 31))
                        pauseRow = i;
            // Jump also resumes, but on a controller it is the button that confirms.
            if (pressed & (Up | Down))
            {
                pauseRow = (pauseRow + (pressed & Up ? 2 : 1)) % 3;
                sound(Menu);
            }
            else if ((pressed & Back) || (ok && pauseRow == 0) || (!ok && (pressed & Jump)) ||
                     (click && inside(230, 151, 180, 31)))
            {
                mode = Running;
                clickBlocked = click;
                sound(Menu);
            }
            else if ((pressed & Help) || (ok && pauseRow == 1) || (click && inside(230, 187, 180, 31)))
            {
                prev = Paused;
                mode = Instructions;
            }
            else if ((pressed & Restart) || (ok && pauseRow == 2) || (click && inside(230, 223, 180, 31)))
            {
                mode = Title;
                choice = 0;
                entrance = 0;
            }
        }
        else if (delay <= 0 && (ok || (pressed & (Jump | Restart)) || (click && inside(230, 213, 180, 32))))
        {
            if (mode == Dead)
                load(stage, true);
            else if (mode == Cleared)
                load(stage + 1);
            else
            {
                prev = Won;
                mode = Scores;
            }
            sound(Menu);
        }
        lastMx = mx;
        lastMy = my;
    }
    void closeScores()
    {
        if (mode != Scores)
            return;
        mode = Title;
        choice = prev == Title ? ScoresRow : 0;
        clickBlocked = (held & Cut) != 0;
        sound(Menu);
    }
    void fail()
    {
        if (mode != Running)
            return;
        mode = Dead;
        whirl = 0;
        deaths++;
        delay = .5f;
        sound(Death);
    }
    // Middle of the ninja's body, where the sword swings from and attacks are measured to.
    float chest() const
    {
        return y - (crouch ? 11 : 22);
    }
    // One hit is fatal. load() brings the ninja back at the last checkpoint.
    void hurt()
    {
        if (god || iframe > 0 || dash > 0 || whirl > 0 || mode != Running)
            return;
        shake = high(shake, 5);
        burst(x, chest(), 26, 0xff3a46, 190);
        burst(x, chest(), 12, 0x75edff, 140);
        sound(Hurt);
        fail();
    }
    void fire(float a, float b, float theta, float speed, bool rocket = false)
    {
        shots[shotId++ % 100] = {a, b, cosine(theta) * speed, sine(theta) * speed, 4.f, rocket};
        sound(EnemyShot);
    }
    void explode(float a, float b, float radius)
    {
        blasts[blastId++ % 12] = {a, b, .4f, radius};
        mark(a, b, radius * .8f, 0);
        burst(a, b, int(radius * .35f), 0xffa52e, 90 + radius * 2.5f);
        shake = high(shake, radius > impactBlast ? 7 : 4);
        sound(Clash);
        float dx = x - a, dy = chest() - b;
        if (dx * dx + dy * dy < radius * radius)
            hurt();
    }
    bool solid(float a, float b) const
    {
        for (int i = 0; i < np + nt; ++i)
        {
            const auto &q = plats[i];
            if (a > q.x && a < q.x + q.w && b > q.top(a) && b < q.bottom && (q.type != 3 || b < q.y + 35) && !fallen(i, a))
                return true;
        }
        return false;
    }
    // Distance a drone's laser travels from its eye before it meets a building.
    float beam(const Enemy &b) const
    {
        float d = 0, c = cosine(b.target), s = sine(b.target);
        while (d < 380 && !solid(b.x + c * d, b.y - 22 + s * d))
            d += 5;
        return d;
    }
    void brute(Enemy &b, const Platform &q, float dx, float dy)
    {
        float a = q.x + (q.type == 1 || q.type == 4 ? 100 : 30), z = q.x + q.w - 30;
        footholds(b, a, z);
        b.launch = 0; // 1 while walking
        if (b.attack > 0)
        {
            b.attack -= dt;
            return;
        }
        bool sees = mag(dx) < 330 && mag(dy) < 150;
        if (sees)
            b.dir = sign(-dx);
        else
        {
            b.clock = high(.6f, b.clock);
            if (b.x <= a || b.x >= z)
                b.dir = b.x <= a ? 1 : -1;
        }
        if (b.clock > .55f && (!sees || mag(dx) > 150))
        {
            float last = b.x;
            b.x = bound(b.x + b.dir * (24 + tier() * 5) * dt, a, z);
            b.launch = b.x != last;
        }
        if (b.clock <= 0)
        {
            float mouthX = b.x + b.dir * 30, mouthY = b.y - 56, reach = high(mag(x - mouthX), 40);
            fire(mouthX, mouthY, angle(bound(y - headHeight - mouthY, -reach * .8f, reach * .8f), reach * b.dir),
                 165 + tier() * 20.f, true);
            burst(mouthX, mouthY, 9, 0xffcf4d, 110);
            b.attack = .32f;
            b.clock = 2.5f - tier() * .25f;
        }
    }
    void drone(Enemy &b, const Platform &q, float dx, int i)
    {
        b.y = b.base + sine(world * 3 + i) * 5;
        if (b.attack > 0)
        {
            b.attack -= dt;
            float ox = x - b.x, oy = y - b.y, c = cosine(b.target), s = sine(b.target), along = ox * c + oy * s;
            if (along > 0 && along < beam(b) + 8 && mag(oy * c - ox * s) < 15)
                hurt();
            if (b.attack <= 0)
                b.clock = 2.5f - tier() * .2f;
            return;
        }
        if (mag(dx) > 320 || mag(b.y - y) > 240)
            b.clock = high(charge + .2f, b.clock);
        // The aim locks for the last part of the charge, which is the player's chance to move.
        if (b.clock > .42f)
            b.target = angle(y - b.y, -dx);
        if (b.clock > charge)
        {
            b.x = bound(b.x + bound(x + sign(dx) * 115 - b.x, -1, 1) * 55 * dt, q.x - 140, q.x + q.w + 140);
            leash(b);
            if (mag(b.y - y) < 240)
                b.base = low(b.base + bound(y - 70 - b.base, -36, 36) * dt, q.y - 50);
            if (b.clock - dt <= charge)
                sound(Warning);
        }
        if (b.clock <= 0)
        {
            b.attack = .3f;
            shake = high(shake, 2);
            sound(EnemyShot);
        }
    }
    void runner(Enemy &b, float dx)
    {
        if (b.vault > 0)
        {
            b.vault = high(0, b.vault - dt);
            float u = 1 - b.vault / glide, land = plats[b.pattern].top(b.target);
            // He steers clear of a roof that gives way while he is in the air.
            b.target += bound(footing(b.pattern, b.target) - b.target, -150 * dt, 150 * dt);
            b.x = b.launch + (b.target - b.launch) * u;
            b.y = b.base + (land - b.base) * u - 70 * 4 * u * (1 - u);
            if (b.vault <= 0)
            {
                b.platform = b.pattern;
                b.y = land;
                b.clock = 1.05f - tier() * .1f;
                b.wait = touchdown;
                burst(b.x, b.y, 6, 0xd1e4fe, 62);
            }
            return;
        }
        b.dir = sign(-dx);
        if (mag(dx) > 270 || mag(b.y - y) > 200)
            b.clock = high(.5f, b.clock);
        if (b.clock > 0)
            return;
        // Follow the player onto a nearby roof, but never onto a checkpoint or a falling ledge.
        b.pattern = b.platform;
        for (int k = 0; k < 2; ++k)
        {
            int to = k ? b.platform : floorId;
            if (to < 0 || (!k && (plats[to].type == 2 || plats[to].type == 7 || plats[to].timer > 0)))
                continue;
            const auto &q = plats[to];
            float a = q.x + (q.type == 1 || q.type == 4 ? 95 : 16);
            b.target = bound(x, a, q.x + q.w - 16);
            b.pattern = to;
            if (k || (mag(b.target - b.x) < 240 && mag(q.y - b.y) < 130))
                break;
        }
        b.target = footing(b.pattern, bound(b.target, b.x - 240, b.x + 240));
        b.launch = b.x;
        b.base = b.y;
        b.vault = glide;
        sound(Leap);
    }
    bool cone(float dx, float dy, float reach)
    {
        if (whirl > 0)
            return swept(dx, dy, reach - 83);
        float distance = dx * dx + dy * dy, dot = dx * cosine(swingAim) + dy * sine(swingAim);
        return slash > 0 && slash <= slashTime - cutStart && distance < reach * reach &&
               (distance < 350 || (dot > 0 && dot * dot > distance * .126f));
    }
    // One wave of the volley, aimed at where the ninja is now.
    void volley(const Enemy &b, bool rage)
    {
        const float a = b.x + b.dir * 18, h = b.y - 52;
        const int n = rage ? 4 : 2;
        for (int i = -n; i <= n; ++i)
            fire(a, h, angle(y - headHeight - h, x - a) + i * .245f, rage ? 218 : 178);
    }
    void land(Enemy &b)
    {
        b.y = b.base;
        quake = quakeTime;
        quakeX = b.x;
        mark(quakeX, plats[0].y, 70, 1);
        shake = high(shake, 13);
        burst(b.x - 26, b.y, 20, 0xd1e4fe, 170);
        burst(b.x + 26, b.y, 20, 0x8f86b5, 200);
        sound(Clash);
        // The arrows still burning in the floor are blown out.
        for (auto &a : arrows)
            if (a.ttl < 0)
                a.ttl = low(a.ttl, .35f - emberTime);
    }
    Assault assault(const Enemy &b) const
    {
        return enraged ? rageOrder[b.pattern % int(sizeof rageOrder / sizeof *rageOrder)]
                       : Assault(b.pattern % Assaults);
    }
    // One wave of the storm. Every other wave slants the other way.
    void wave(int n)
    {
        const float tilt = n % 2 ? -rainTilt : rainTilt;
        for (int k = -5; k <= 5; ++k)
        {
            const float middle = x + k * laneGap;
            if (middle < -30 || middle > 670)
                continue;
            lanes[laneId++ % 28] = {middle, tilt, rainLead + rainSpread};
            for (int j = 0; j < 7; ++j)
                arrows[arrowId++ % 240] = {middle + (random() * 2 - 1) * rainHalf, tilt,
                                           rainLead + rainSpread * (j + random()) / 7};
        }
    }
    void rain()
    {
        bool struck = false;
        const float floor = plats[0].y, top = y - (crouch ? 22 : 42);
        for (auto &q : lanes)
            q.ttl -= dt;
        for (auto &q : arrows)
        {
            if (q.ttl <= -emberTime)
                continue;
            const float before = q.ttl;
            q.ttl -= dt;
            if (before <= 0)
                continue;
            const float ux = sine(q.tilt), uy = cosine(q.tilt), far = high(q.ttl, 0) * rainSpeed;
            for (float d = far; d < far + 30; d += 7)
                if (mag(q.x - ux * d - x) < 8 && floor - uy * d > top && floor - uy * d < y)
                    hurt();
            // They burn straight through the ledges, so nobody can shelter under one.
            for (int i = 1; i < np; ++i)
            {
                const float up = (floor - plats[i].y) / uy, a = q.x - ux * up;
                if (before * rainSpeed > up && far <= up && a > plats[i].x && a < plats[i].x + plats[i].w)
                    burst(a, plats[i].y, 2, 0xffa52e, 90);
            }
            if (q.ttl <= 0)
            {
                struck = struck || int(&q - arrows) % 7 == 0;
                burst(q.x, floor - 3, 3, int(&q - arrows) % 2 ? 0xffcf4d : 0xff5a2a, 130);
                if (int(&q - arrows) % 7 == 3)
                    mark(q.x, floor + 6, 30, 0);
                shake = high(shake, 3.5f);
            }
        }
        if (struck)
            sounds |= muted ? 0 : 1 << Rainfall;
    }
    void rouse(Enemy &b)
    {
        enraged = true;
        roar = roarTime;
        b.pattern = 0;
        b.attack = b.stun = b.wait = quake = 0;
        b.clock = cutLead;
        b.dir = sign(x - b.x);
        // His roar blows everything he has in the air apart.
        for (auto &q : shots)
            if (q.ttl > 0)
            {
                burst(q.x, q.y, 5, 0xff663f, 110);
                q.ttl = 0;
            }
        for (auto &q : arrows)
            q.ttl = -emberTime;
        for (auto &q : lanes)
            q.ttl = 0;
        mark(b.x, b.y, 70, 1);
        shake = 14;
        stop = .09f;
        burst(b.x, b.y - 60, 46, 0xff354b, 330);
        burst(b.x, b.y - 60, 24, 0xfff0d0, 250);
        sound(Roar);
    }
    void cutline(Enemy &b)
    {
        if (b.attack > 0)
        {
            b.attack -= dt;
            cutR += cutSpeed * dt;
            // The line is thin: a crouching ninja is under it, and a jumping one over it.
            if (mag(mag(x - cutX) - cutR) < 14 && y - 3 > cutY - 4 && y - (crouch ? 22 : 44) < cutY + 4)
                hurt();
            for (int side = -1; side <= 1; side += 2)
            {
                const float a = cutX + side * cutR;
                if (a > 0 && a < 640)
                    burst(a, cutY, 1, random() < .5f ? 0xff354b : 0xfff0d0, 150);
            }
            if (b.attack <= 0)
            {
                b.clock = 1.05f;
                b.pattern++;
            }
            return;
        }
        const float before = b.clock;
        b.clock -= dt;
        if (b.clock > cutLock)
        {
            b.dir = sign(x - b.x);
            cutY = level - waist;
        }
        if (before > cutLock && b.clock <= cutLock)
            sound(Warning);
        if (b.clock <= 0)
        {
            b.attack = cutTime;
            cutX = b.x;
            cutR = 24;
            cutAge = 0;
            shake = high(shake, 11);
            stop = .07f;
            burst(b.x + b.dir * 40, cutY, 30, 0xfff0d0, 300);
            sound(Moonsplit);
        }
    }
    // The shock runs through the whole arena, so only a ninja in the air escapes it.
    void tremor(Enemy &b)
    {
        quake -= dt;
        if (quake < quakeTime - quakeHit || floorId < 0 || daze > 0 || god || whirl > 0)
            return;
        daze = stunTime;
        dash = slash = vx = buffer = swordBuffer = dashBuffer = 0;
        // His next blow falls just after the ninja recovers, so being stunned is dangerous but not fatal.
        b.clock = high(b.clock, stunTime + .35f);
        burst(x, y - 30, 14, 0xffcf4d, 110);
        sound(Hurt);
    }
    void boss(Enemy &b)
    {
        if (undead)
        {
            deadKing(b);
            return;
        }
        // He fights faster from half health, and rages from 30%.
        const bool rage = b.hp <= bossLife / 2;
        if (quake > 0)
            tremor(b);
        if (!enraged && b.hp <= rageLife && b.vault <= 0)
            rouse(b);
        const int type = assault(b);
        if (roar > 0)
        {
            // The force of it pushes the ninja out of his reach.
            roar -= dt;
            shake = high(shake, 5);
            if (mag(x - b.x) < 150)
                x = bound(x + sign(x - b.x) * 190 * dt, 12, end - 12);
            return;
        }
        if (b.stun > 0)
        {
            b.stun -= dt;
            return;
        }
        if (b.vault > 0)
        {
            b.vault = high(0, b.vault - dt);
            float u = 1 - b.vault / leapTime;
            b.x = b.launch + (b.target - b.launch) * u;
            b.y = b.base - 156 * 4 * u * (1 - u);
            b.dir = sign(x - b.x);
            if (mag(x - b.x) < 32 && mag(y - b.y) < 53)
                hurt();
            if (b.vault <= 0)
                land(b);
            return;
        }
        if (type == Cutline)
        {
            cutline(b);
            return;
        }
        if (b.attack > 0)
        {
            const float before = b.attack;
            b.attack -= dt;
            const float ahead = (x - b.x) * b.dir;
            if (type == Volley)
            {
                if (before > .15f && b.attack <= .15f)
                    volley(b, rage);
            }
            else if (type == Upslash)
            {
                if (b.attack > upslashTime * .4f)
                {
                    b.x = bound(b.x + b.dir * dt * 130, 60, 580);
                    if (ahead > -10 && ahead < 132 && y > b.y - 140)
                        hurt();
                }
            }
            else if (type == Rush)
            {
                b.x = bound(b.x + b.dir * dt * (rage ? 710 : 580), 60, 580);
                if (b.x <= 60 || b.x >= 580)
                    b.attack = 0;
                // The levelled blade reaches further than his body, but is easier to jump.
                if ((mag(ahead) < 52 && y > 224) || (ahead > 0 && ahead < 118 && y > 248))
                    hurt();
            }
            else
            {
                // rain() moves the arrows and hits with them.
                if (b.wait < stormWaves(rage) && stormTime(rage) - b.attack >= b.wait * stormGap(rage))
                    wave(int(b.wait++));
            }
            if (b.attack <= 0)
            {
                b.clock = rage ? 1.05f : 1.43f;
                b.wait = 0;
                if (type == Rush)
                {
                    b.stun = stunTime;
                    shake = high(shake, 9);
                    burst(b.x + b.dir * 30, b.y - 50, 26, 0xffec94, 190);
                    sound(Clash);
                }
                else if (type != Upslash)
                {
                    b.vault = leapTime;
                    b.launch = b.x;
                    b.target = x > 320 ? 105.f : 535.f;
                    burst(b.x, b.y - 10, 23, 0xee55ba);
                    sound(Dash);
                }
                b.pattern++;
            }
            return;
        }
        // The upward slash commits to a side early, so the ninja can dash behind him.
        if (type != Upslash || b.clock > .35f)
            b.dir = sign(x - b.x);
        b.clock -= dt;
        if (b.clock > .6f)
        {
            b.target = x;
            if (mag(x - b.x) > 96)
                b.x += b.dir * dt * (rage ? 100 : 67) * (type == Upslash ? 2.2f : 1.f);
            // He closes in before the upward slash, but does not chase forever.
            if (type == Upslash && b.clock - dt <= .6f && mag(x - b.x) > 118 && b.wait < 1.2f)
            {
                b.wait += dt;
                b.clock += dt;
            }
            if (b.clock - dt <= .6f)
                sound(type == Storm ? Loose : Warning);
        }
        if (b.clock <= 0)
        {
            b.wait = 0;
            if (type == Volley)
            {
                volley(b, rage);
                b.attack = .15f + volleyGap;
            }
            else if (type == Upslash)
            {
                b.attack = upslashTime;
                shake = high(shake, 3);
                sound(Swipe);
            }
            else if (type == Rush)
                b.attack = 1.03f;
            else
            {
                b.attack = stormTime(rage);
                shake = high(shake, 4);
            }
        }
    }
    void clash(float a, float b)
    {
        shake = high(shake, 2);
        // The tornado hits too often to halt the game each time.
        stop = whirl > 0 ? 0 : .033f;
        if (whirl > 0)
            zap(a, b);
        sound(Clash);
        burst(a, b, 10, 0xffec94, 156);
        score += 40;
        if (whirl <= 0 && sine(swingAim) > .59f && floorId < 0)
        {
            vy = -290;
            air = 1;
        }
    }
    // Harm done to an enemy by something other than the sword, such as a falling lantern.
    void fell(Enemy &b, int harm)
    {
        if (!b.hp || b.kind == Demon)
            return;
        const float cy = b.y - (b.kind == Flyer ? 15 : b.kind == Drone ? 22 : b.kind == Brute ? 32 : 21);
        b.hp = b.hp > harm ? b.hp - harm : 0;
        b.flash = .115f;
        sound(Clash);
        burst(b.x, cy, 10, 0xffec94, 156);
        if (b.hp)
            return;
        burst(b.x, cy, 28, 0xff4162, 211);
        slain();
        score += 150;
    }
    float crowEdge(int dir) const
    {
        return cam + (dir > 0 ? -30 : 670);
    }
    void sendCrow(int dir, float height, float wait)
    {
        for (auto &c : crows)
            if (!c.live)
            {
                // Near the edge of the screen it comes in later, which leaves as much time to react as anywhere else.
                wait += high(0, crowNotice - mag(x - crowEdge(dir))) / 205;
                c = {crowEdge(dir), bound(y - 100 + random() * 90, 62 - viewDrop(), 300), 0, wait, height, dir, true, false};
                return;
            }
    }
    // Crows never pass through a building, so they climb over whatever is just ahead.
    float clearance(float a, int dir) const
    {
        float top = 1000;
        for (int i = 0; i < np + nt; ++i)
        {
            const auto &q = plats[i];
            if (q.type != 3 && a + high(0, dir * crowSight) > q.x && a - high(0, -dir * crowSight) < q.x + q.w)
                top = low(top, low(q.top(a), q.top(a + dir * crowSight)));
        }
        return top - crowLow;
    }
    void flyCrows()
    {
        // The Oni King fights alone.
        if (stage == EclipseShrine)
            return;
        // None come into a shaft, where there is no room to dodge them.
        if (shaft() >= 0)
            flock = high(flock, 1.2f);
        flock -= dt;
        if (flock <= 0)
        {
            const int dir = random() < .5f ? 1 : -1;
            const float height = random() < .5f ? crowHigh : crowLow;
            sendCrow(dir, height, crowWarning);
            // Sometimes one follows from the other side, at the same height so that a single move can beat both.
            const bool pair = random() < .2f + tier() * .08f;
            if (pair)
                sendCrow(-dir, height, crowWarning + .3f);
            sound(Warning);
            flock = 2.2f - tier() * .2f + random() * (4 - tier() * .5f) + (pair ? .8f : 0.f);
        }
        for (auto &c : crows)
        {
            if (!c.live)
                continue;
            if (c.wait > 0)
            {
                c.wait -= dt;
                c.x = crowEdge(c.dir);
                // Close to the edge there is no time to steer after coming in, so it lines up while it waits.
                if (mag(x - c.x) < crowNotice)
                    c.y += bound(y - c.height - c.y, -200 * dt, 200 * dt);
                c.y = low(c.y, clearance(c.x, c.dir));
                continue;
            }
            // One from behind also keeps up with the camera, so running away does not shake it off.
            const float speed = 205 + tier() * 15 + high(0, camSpeed * c.dir), ahead = (x - c.x) * c.dir;
            if (ahead < crowLock * high(speed - vx * c.dir, 60))
                c.locked = true;
            // A stunned ninja cannot dodge, so crows pass high above.
            float goal = daze > 0 ? y - 110 : c.locked ? c.y : y - c.height;
            const float roof = clearance(c.x, c.dir);
            const bool climb = roof < low(goal, c.y);
            goal = low(goal, roof);
            // It soars up the sides of high buildings.
            const float limit = climb || daze > 0 ? high(520, (c.y - roof) * 7) : 170.f;
            c.vy += (bound((goal - c.y) * 7, -limit, limit) - c.vy) * dt * 16;
            c.x += c.dir * speed * dt;
            c.y += c.vy * dt;
            if (c.x < cam - 60 || c.x > cam + 700)
            {
                c.live = false;
                continue;
            }
            const float dx = c.x - x;
            if (cone(dx, c.y - chest(), 83))
            {
                c.live = false;
                slain();
                clash(c.x, c.y);
                burst(c.x, c.y, 18, 0x6a5cc0, 190);
            }
            else if (daze <= 0 && mag(dx) < 21 && mag(c.y - chest()) < (crouch ? 15 : 24))
                hurt();
        }
    }
    void foes()
    {
        rain();
        flyCrows();
        ghosts();
        if (mode != Running)
            return;
        for (int i = 0; i < ne; ++i)
        {
            auto &b = enemies[i];
            if (!b.hp || b.drop > 0 || (b.kind != Demon && mag(b.x - x) > 490))
                continue;
            float dx = b.x - x, dy = b.y - y, cy = b.y - (b.kind == Demon ? 44 : b.kind == Flyer ? 15
                                                             : b.kind == Drone ? 22
                                                             : b.kind == Brute ? 32
                                                                               : 21);
            b.flash -= dt;
            if (b.lastHit != swings && !(b.kind == Demon && phased()) && cone(dx, cy - chest(), b.kind == Demon ? 100 : b.kind == Brute ? 92 : 83))
            {
                b.lastHit = swings;
                if (b.kind == Demon && roar > 0)
                {
                    burst(b.x, cy, 8, 0x75edff, 156);
                    sound(Clash);
                    boss(b);
                    continue;
                }
                b.hp = high(0, b.hp - (whirl > 0 ? whirlHarm : 1));
                b.flash = .115f;
                clash(b.x, cy);
                if (!b.hp && b.kind == Demon)
                {
                    // The first time he falls, he rises again.
                    if (undead)
                        beginPassing(b);
                    else
                        beginRebirth(b);
                    return;
                }
                if (!b.hp)
                {
                    burst(b.x, cy, 28, 0xff4162, 211);
                    slain();
                    score += 150;
                    continue;
                }
            }
            if (b.kind == Demon)
            {
                boss(b);
                // He is safe to touch while stunned, so the ninja can get close.
                if (b.vault <= 0 && b.stun <= 0 && roar <= 0 && !phased() && !(undead && b.attack > 0 && spell == GhostStep) &&
                    mag(x - b.x) < 34 && y > 216)
                    hurt();
                continue;
            }
            auto q = plats[b.platform];
            b.clock -= dt;
            b.wait = high(0, b.wait - dt);
            if (q.timer > .68f && !hovers(b.kind) && b.vault <= 0)
                continue;
            if (b.kind == Brute)
                brute(b, q, dx, dy);
            else if (b.kind == Drone)
                drone(b, q, dx, i);
            else if (b.kind == Runner)
                runner(b, dx);
            else if (b.kind == Patrol)
            {
                float a = q.x + 16, z = q.x + q.w - 16;
                if (q.type == 1 || q.type == 4)
                    a = q.x + 85;
                footholds(b, a, z);
                if (b.attack > 0)
                {
                    b.attack -= dt;
                    b.x = bound(b.x + b.dir * dt * 188, a, z);
                    if (mag(dx) < 55 && dx * b.dir < 10 && mag(dy) < 35)
                        hurt();
                    if (b.attack <= 0)
                        b.clock = .87f;
                }
                else if (mag(dx) < 85 && mag(dy) < 45)
                {
                    b.dir = sign(-dx);
                    b.clock = low(.41f, b.clock);
                    if (b.clock <= 0)
                    {
                        b.attack = .18f;
                        sound(Swipe);
                    }
                }
                else
                {
                    b.clock = high(.41f, b.clock);
                    if (b.x <= a || b.x >= z)
                        b.dir = b.x <= a ? 1 : -1;
                    b.x = bound(b.x + b.dir * (43 + tier() * 10) * dt, a, z);
                }
            }
            else if (b.kind == Thrower)
            {
                b.dir = sign(-dx);
                if (mag(dx) > 350 || mag(dy) > 240)
                    b.clock = high(.5f, b.clock);
                if (b.clock <= 0 && mag(dx) < 350 && mag(dy) <= 240)
                {
                    float t = angle(-dy, -dx);
                    fire(b.x, b.y - headHeight, t, 147 + tier() * 26);
                    if (stage == EmberKeep)
                        fire(b.x, b.y - headHeight, t + b.dir * .24f, 173);
                    b.clock = 2.1f - tier() * .22f;
                    b.wait = throwTime;
                }
            }
            else
            {
                b.y = b.base + sine(world * 4 + i) * 19;
                if (mag(dx) < 210 && mag(dy) < 220)
                {
                    b.x -= sign(dx) * dt * (58 + tier() * 12);
                    leash(b);
                    b.base += bound(y - 6 - b.base, -62, 62) * dt;
                }
            }
            // Crouching gets under a flier but not past an enemy on the ground.
            const bool under = crouch && hovers(b.kind);
            if (b.flash <= 0 && mag(dx) < (b.kind == Brute ? 29 : 23) &&
                mag(cy - (under ? chest() : y - 22)) < (under ? 17 : 28))
                hurt();
        }
        for (auto &q : shots)
            if (q.ttl > 0)
            {
                q.x += q.vx * dt;
                q.y += q.vy * dt;
                q.ttl -= dt;
                if (cone(q.x - x, q.y - chest(), 78))
                {
                    q.ttl = 0;
                    score += 25;
                    burst(q.x, q.y, 9, 0x68faff);
                    if (whirl > 0)
                        zap(q.x, q.y);
                    sound(Clash);
                    if (q.rocket)
                        explode(q.x, q.y, wideBlast);
                }
                else if (mag(q.x - x) < 15 && mag(q.y - chest()) < (crouch ? 11 : 20) && dash <= 0)
                {
                    q.ttl = 0;
                    if (q.rocket)
                        explode(q.x, q.y, wideBlast);
                    else
                        hurt();
                }
                else if (q.rocket && solid(q.x, q.y))
                {
                    q.ttl = 0;
                    explode(q.x, q.y, impactBlast);
                }
            }
    }
    // The player and grounded enemies inherit a lift's displacement before collision checks.
    void platforms()
    {
        if (stage != JadeFalls && stage != EmberKeep)
            return;
        for (int i = 0; i < np; ++i)
        {
            auto &q = plats[i];
            if (q.type != 3)
                continue;
            float last = q.y;
            if (stage == JadeFalls)
                q.y = q.origin + 26 * sine(world * 2.35f + i * 2);
            else if (floorId == i || q.timer > 0)
            {
                q.timer += dt;
                if (q.timer > .68f)
                {
                    if (floorId == i)
                    {
                        floorId = -1;
                        coy = .085f;
                    }
                    q.y = q.origin + 850 * (q.timer - .68f);
                    if (q.timer > 2.9f)
                    {
                        q.timer = 0;
                        q.y = q.origin;
                    }
                }
            }
            if (floorId == i)
                y += q.y - last;
            for (int j = 0; j < ne; ++j)
                if (enemies[j].platform == i && !hovers(enemies[j].kind) &&
                    (enemies[j].kind != Runner || enemies[j].vault <= 0))
                    enemies[j].y = q.y;
        }
    }
    void move(int taps)
    {
        // A stunned ninja ignores every key, but still falls.
        const int keys = daze > 0 ? 0 : held;
        if (daze > 0)
        {
            daze -= dt;
            taps = 0;
        }
        int direction = int((keys & Right) != 0) - int((keys & Left) != 0);
        if ((taps & Jump) && !fly)
            buffer = .115f;
        if (taps & Dodge)
            dashBuffer = .085f;
        if ((taps & Cut) && !clickBlocked)
            swordBuffer = .078f;
        if (taps & Ultimate)
            furyBuffer = .15f;
        if (furyBuffer > 0 && fury >= furyFull && whirl <= 0 && dash <= 0 && daze <= 0)
            beginWhirl();
        // In the tornado he can only walk.
        if (whirl > 0)
            buffer = dashBuffer = swordBuffer = 0;
        if (floorId >= 0)
            coy = .09f;
        if (fly)
            airDash = true;
        kickTime -= dt;
        hold -= dt;
        if (dash <= 0)
        {
            if (buffer > 0 && hold > 0 && coy <= 0 && !fly)
                kickOff();
            if (buffer > 0 && (coy > 0 || air))
            {
                if (coy <= 0)
                {
                    air = 0;
                    flip = flipTime;
                    flipDir = direction ? direction : face;
                    burst(x, y, 10, 0x8beeff, 90);
                }
                buffer = coy = 0;
                vy = -402;
                floorId = -1;
                sound(Leap);
            }
            if (dashBuffer > 0 && cool <= 0 && (floorId >= 0 || airDash))
            {
                dashBuffer = 0;
                dash = .135f;
                cool = .68f;
                // Off a wall he can only dash away from it.
                dashDir = grip ? -wallSide : direction ? direction : face;
                grip = false;
                airDash = false;
                vy = 0;
                iframe = high(iframe, .18f);
                sound(Dash);
            }
            if (!clickBlocked && ((keys & Cut) || swordBuffer > 0) && lock <= 0 && whirl <= 0)
            {
                swordBuffer = 0;
                swingAim = aim;
                slash = slashTime;
                lock = slashTime + slashRest;
                sheathed = 0;
                slashDir = cosine(aim) < 0 ? -1 : 1;
                flip = 0;
                swings++;
                sound(Swipe);
            }
            if (kickTime > 0)
                vx = kickDir * kickSpeed;
            else if (direction)
                vx = direction * (crouch ? sneakSpeed : 214.f);
            else if (leapt && !grip)
                vx *= .998f; // A kick carries him across by itself.
            else
                vx *= floorId >= 0 ? .38f : .77f;
            if (!(keys & Jump) && vy < -165)
                vy = -165;
        }
        const bool clinging = clings(direction);
        if (!clinging)
        {
            grip = false;
            wallTime = scrape = 0;
        }
        const float last = y, lastX = x;
        const int lastFloor = floorId;
        if (dash > 0)
        {
            x += dashDir * dt * 625;
            burst(x, y - 18, 1, 0x75edff, 50);
        }
        else
        {
            x += vx * dt;
            if (fly)
                vy = (int((keys & Down) != 0) - int((keys & (Jump | Up)) != 0)) * flySpeed;
            else if (clinging)
                holdWall(keys);
            else
                vy = low(whirl > 0 ? whirlFall : 575, vy + dt * 1050);
            y += vy * dt;
        }
        x = bound(x, 12, end - 12);
        meetWalls(lastX, last, direction);
        if (fly)
            y = bound(y, -40, 350);
        floorId = -1;
        for (int i = 0; i < np + nt; ++i)
        {
            auto q = plats[i];
            if (q.timer > .68f || x < q.x - 6 || x > q.x + q.w + 6 || fallen(i, x))
                continue;
            // Compare with the surface under the previous position so stairs can be climbed at any speed.
            const float top = q.top(x), before = q.top(lastX);
            const bool descending = lastFloor >= 0 && vy >= 0 && (q.type == 5 || plats[lastFloor].type == 5) &&
                                    y < top && top - y < 6;
            // The same goes for one who flies in low over stairs that lead onto it.
            const bool overStairs = (i > 0 && i < np && plats[i - 1].type == 5 && lastX <= q.x && q.x - plats[i - 1].x - plats[i - 1].w < 1) ||
                                    (i + 1 < np && plats[i + 1].type == 5 && lastX >= q.x + q.w && plats[i + 1].x - q.x - q.w < 1);
            const float reach = overStairs || (lastFloor >= 0 && plats[lastFloor].type == 5) ? 4.f : 0.f;
            if (!descending && (last > before + reach || y < top || (vy < 0 && q.type != 5)))
                continue;
            // Where stairs meet a terrace both are in reach. Stand on the higher one.
            if (i + 1 < np && mag(plats[i + 1].x - q.x - q.w) < 1 && x >= plats[i + 1].x &&
                plats[i + 1].top(x) <= top)
                continue;
            if (vy > 200)
            {
                burst(x, y, 5, 0xd1e4fe, 62);
                landed = landTime;
            }
            y = top;
            floorId = i;
            level = top;
            if (q.type != 3)
                safeFloor = i;
            vy = 0;
            air = 1;
            airDash = true;
            grip = leapt = false;
            wallKey = kicks = 0;
            kickTime = hold = 0;
            if (q.type == 2 && i > save)
            {
                save = i;
                saveScore = score;
                saveStash = stash;
                saveKills = kills;
                saveFury = fury;
                banner = 1.45f;
                sound(Checkpoint);
                burst(x, y - 26, 28, 0x60ffee);
            }
            if ((q.type == 1 || q.type == 4) && x > q.x + 19 && x < q.x + 78)
                hurt();
            break;
        }
        if (floorId >= 0 || dash > 0 || fly)
            flip = 0;
        crouch = ((keys & Down) || daze > 0) && floorId >= 0 && dash <= 0 && whirl <= 0 && !fly;
        if (y > 404 && god)
        {
            // God mode survives a fall by going back to the last solid ground.
            const auto &q = plats[floorId = safeFloor];
            x = footing(safeFloor, q.x + q.w / 2);
            y = q.top(x);
            vx = vy = dash = 0;
            sound(Checkpoint);
            burst(x, y - 22, 20, 0x75edff);
        }
        else if (y > 404)
            fail();
        if (mode == Running)
            prick();
        look();
        if (stage != EclipseShrine)
        {
            for (int i = 0; i < ng; ++i)
            {
                auto &j = gems[i];
                if (!j.taken && mag(j.x - x) < 21 && mag(j.y - y + 22) < 27)
                {
                    j.taken = true;
                    sound(Collect);
                    score += 50;
                    burst(j.x, j.y, 6, 0xffd24b, 70);
                    if (++stash >= 8)
                    {
                        stash = 0;
                        score += 200;
                    }
                }
            }
            if (x > end - 90 && floorId == np - 1 && !enemies[ne - 1].hp)
            {
                mode = Cleared;
                delay = .32f;
                sound(Clear);
                score += 500;
            }
        }
    }
    // A critically damped spring: it eases in and out of every move and never overshoots.
    static void follow(float &value, float &speed, float goal, float stiffness)
    {
        speed += (stiffness * stiffness * (goal - value) - 2 * stiffness * speed) * dt;
        value += speed * dt;
    }
    float viewDrop() const
    {
        return high(0, lift);
    }
    void effects(float step)
    {
        shake = high(0, shake - step * 24);
        for (auto &m : sparks)
            if (m.ttl > 0)
            {
                m.ttl -= step;
                m.x += m.vx * step;
                m.y += m.vy * step;
                m.vy += 380 * step;
            }
        for (auto &q : blasts)
            q.ttl -= step;
        cutAge += step;
        discharge += step;
        for (auto &q : zaps)
            q.ttl -= step;
        sky.age += step;
        sky.farAge += step;
        const Enemy &b = enemies[0];
        const bool dark = stage == EclipseShrine && b.hp > 0 && b.vault <= 0 && b.stun <= 0 &&
                          (entrance > 0 || roar > 0 || undead || (assault(b) == Cutline && (b.attack > 0 || b.clock < cutLead)) ||
                           (assault(b) == Storm && (b.attack > 0 || b.clock < .6f)));
        gloom = bound(gloom + (dark && !undead ? 3.2f : -1.6f) * step, 0, 1);
        const bool green = passing > 0 ? passing < 1.2f : undead || rebirth > wispsAt;
        haunt = bound(haunt + (green ? .55f : -.8f) * step, 0, 1);
    }
    // A controller aims with the right stick. At rest, the sword follows the way he moves, or looks.
    void padAim(float &dx, float &dy) const
    {
        dx = stickX * 60;
        dy = stickY * 60;
        if (dx * dx + dy * dy > 4)
            return;
        dx = float(int((held & Right) != 0) - int((held & Left) != 0));
        // Down crouches on the ground, so it only aims in the air.
        dy = float(int((held & Down) && floorId < 0) - int((held & Up) != 0));
        if (dx == 0 && dy == 0)
            dx = float(face);
        dx *= 60;
        dy *= 60;
    }
    void update(float seconds, int keys, int taps, float mouseX, float mouseY)
    {
        float frame = bound(seconds, 0, .075f);
        time += frame;
        delay -= frame;
        held = keys;
        pressed = taps;
        mx = mouseX;
        my = mouseY;
        if (!(held & Cut))
            clickBlocked = false;
        const Mode before = mode;
        const bool frozen = devOpen;
        menu();
        if (frozen || devOpen)
        {
            queued = 0;
            return;
        }
        if (mode != Running || before != Running)
        {
            queued = 0;
            // Let the fatal blow play out, so it is clear what landed it.
            if (mode == Dead)
                effects(frame);
            return;
        }
        queued |= pressed;
        acc += frame;
        elapsed += frame;
        while (acc >= dt && mode == Running)
        {
            acc -= dt;
            if (stop > 0)
            {
                stop -= dt;
                continue;
            }
            world += dt;
            banner -= dt;
            buffer -= dt;
            coy -= dt;
            swordBuffer -= dt;
            dashBuffer -= dt;
            furyBuffer -= dt;
            furyGlow -= dt;
            slash -= dt;
            if (slash <= 0)
                sheathed = low(1, sheathed + dt / ((held & Cut) ? slashRest : sheatheTime));
            flip -= dt;
            landed -= dt;
            lock -= dt;
            dash -= dt;
            cool -= dt;
            iframe -= dt;
            effects(dt);
            if (entrance > 0)
            {
                playEntrance(queued);
                queued = 0;
                moveScarf();
                continue;
            }
            if (rebirth > 0 || passing > 0)
            {
                if (rebirth > 0)
                    playRebirth(queued);
                else
                    playPassing();
                queued = 0;
                moveScarf();
                continue;
            }
            float dx = mx + cam - x, dy = my - chest() - viewDrop();
            if (pad)
                padAim(dx, dy);
            if (daze <= 0 && dx * dx + dy * dy > 4)
                aim = angle(dy, dx);
            if (daze <= 0 && mag(dx) > 2)
                face = sign(dx);
            spin();
            platforms();
            crumble();
            move(queued);
            queued = 0;
            moveScarf();
            if (mode == Running)
                foes();
            if (mode == Running)
                lightning();
            if (mode == Running)
                swingLanterns();
        }
    }
    void render();
    void scene();
    void templeBack();
    void templeDecor(float offset);
    void masonry(float a, float b, float w, float h, float offset);
    void templeGround(const Platform &q, int i, float offset);
    Look pose() const;
    void hangScarf();
    void moveScarf();
    void drawTail(int k, float px, float py);
    void ninja(float px, float py);
    void oniKing(const Enemy &v, float a, float b, bool warn);
    void dizzy(float a, float b);
    void army();
    void beginEntrance();
    void endEntrance(bool skipped);
    void playEntrance(int taps);
    void eclipseFlare();
    void kingWalks(const Enemy &v, float a, float b);
    void title();
    void raiseDead();
    void beginRebirth(Enemy &b);
    void endRebirth();
    void playRebirth(int taps);
    void beginPassing(Enemy &b);
    void playPassing();
    void victory();
    void clearGhosts();
    void standBy();
    void deadKing(Enemy &b);
    void ghosts();
    bool phased() const;
    float presence() const;
    void deadKingArt(const Enemy &v, float a, float b);
    void fallenKing(const Enemy &v, float a, float b);
    void graveyard(float offset);
    void hauntFront(float offset);
    void ghostFire(float a, float b, float w, float h, int i, float alpha = 1, float lean = 0);
    void deadTitle();
    void arrowRain();
    void cutlineArt(const Enemy &v, float a, float b);
    void setSky();
    void lightning();
    bool aimBolt();
    void strike();
    void slay(Enemy &b, float damage);
    void beginWhirl();
    void spin();
    bool swept(float dx, float dy, float extra) const;
    void slain();
    void zap(float a, float b);
    void flashSky();
    float whirlLight() const;
    void whirlBolts(float offset);
    void tornado(float px, float py, bool front);
    void furyBar();
    float skyLight() const;
    void skyBack(float offset);
    void skyFront(float offset);
    void setCrumble();
    void crumble();
    void crumbleBack(float offset);
    void crumbleFront(float offset);
    // What a collapsing roof means for everyone on it: whether it is open at px, where the floor is (1000 for
    // none), the nearest place to px that stays up, and the limits for an enemy who walks between a and z.
    bool fallen(int plat, float px) const;
    float floorAt(float px) const;
    float footing(int plat, float px) const;
    void footholds(const Enemy &b, float &a, float &z) const;
    void uproot(int plat, float middle, float &a, float &b, float &lean) const;
    template <class Draw> void stretches(int plat, float from, float to, Draw draw) const;
    void setTowers();
    void stockShaft(int i);
    void leash(Enemy &b) const;
    int shaft() const;
    template <class Face> void walls(Face face) const;
    void meetWalls(float lastX, float lastY, int direction);
    bool clings(int direction) const;
    void holdWall(int keys);
    void kickOff();
    float shaftFace(int strip, int side) const;
    void prick();
    void look(bool jump = false);
    void towerArt(float offset);
    void setLanterns();
    void swingLanterns();
    void lanternsBack(float offset);
    void lanternsFront(float offset);
    void overlay();
    void devPanel();
    void sprite(Tile q, float a, float b, float w = 0, float h = 0, float rot = 0, int tint = 0xffffff,
                float alpha = 1, int sheet = 0);
    void show(const Reel &q, int i, float a, float b, int dir = 1, float rot = 0, float size = 1, int tint = 0xffffff,
              float alpha = 1);
    void box(float a, float b, float w, float h, int color, float alpha = 1);
    void label(const char *str, float a, float b, float size = 1, int tint = 0xffffff, bool center = true);
    void number(int n, int digits, float a, float b, int tint = 0xffffff);
    void button(int a, int b, const char *str, bool active = true);
};
} // namespace blast
