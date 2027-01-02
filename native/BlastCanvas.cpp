#include <algorithm>
#include <cmath>
#include "Opening.h"
#include "Undead.h"
#include <godot_cpp/classes/node2d.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/godot.hpp>

using namespace godot;

class BlastCanvas : public Node2D
{
    GDCLASS(BlastCanvas, Node2D)

    blast::Run game;

protected:
    static void _bind_methods()
    {
        ClassDB::bind_method(D_METHOD("frame_commands"), &BlastCanvas::frame_commands);
        ClassDB::bind_method(D_METHOD("scene_info"), &BlastCanvas::scene_info);
        ClassDB::bind_method(D_METHOD("ledges"), &BlastCanvas::ledges);
        ClassDB::bind_method(D_METHOD("marks"), &BlastCanvas::marks);
        ClassDB::bind_method(D_METHOD("weak_spots"), &BlastCanvas::weak_spots);
        ClassDB::bind_method(D_METHOD("set_layered", "on"), &BlastCanvas::set_layered);
        ClassDB::bind_method(D_METHOD("advance", "seconds", "held", "pressed", "mouse"), &BlastCanvas::advance);
        ClassDB::bind_method(D_METHOD("set_pad", "kind", "aim"), &BlastCanvas::set_pad);
        ClassDB::bind_method(D_METHOD("sound_flags"), &BlastCanvas::sound_flags);
        ClassDB::bind_method(D_METHOD("wants_fullscreen"), &BlastCanvas::wants_fullscreen);
        ClassDB::bind_method(D_METHOD("menu_info"), &BlastCanvas::menu_info);
        ClassDB::bind_method(D_METHOD("run_info"), &BlastCanvas::run_info);
        ClassDB::bind_method(D_METHOD("close_scores"), &BlastCanvas::close_scores);
        ClassDB::bind_method(D_METHOD("take_request"), &BlastCanvas::take_request);
    }

public:
    int advance(double seconds, int held, int pressed, Vector2 mouse)
    {
        game.update(static_cast<float>(seconds), held, pressed, mouse.x, mouse.y);
        game.render();
        // The open dev menu counts as a pause, so the mouse pointer is visible on it.
        return game.devOpen ? blast::Paused : game.mode;
    }

    // The kind of controller in use, as in blast::Pad, and where its right stick points.
    void set_pad(int kind, Vector2 aim)
    {
        game.pad = kind;
        game.stickX = aim.x;
        game.stickY = aim.y;
    }

    // A bit for each Cue that starts, and from bit 40 on what the sound should do.
    int64_t sound_flags()
    {
        const int64_t flags = game.sounds | int64_t(game.entrance > 0 || game.rebirth > 0) << 40 | int64_t(game.quiet) << 41 | int64_t(game.muted) << 42 | int64_t(game.undead) << 43;
        game.sounds = 0;
        return flags;
    }

    bool wants_fullscreen()
    {
        const bool requested = game.fullscreen;
        game.fullscreen = false;
        return requested;
    }

    // For title_view.gd: whether the title is on screen, whether the controls are, the chosen row, and
    // whether the sound is off.
    PackedFloat32Array menu_info() const
    {
        const float info[] = {float(game.onTitle()), float(game.mode == blast::Instructions), float(game.choice),
                              float(game.muted)};
        return pack(info, 4);
    }

    // For score_view.gd: whether the high scores follow a victory, and the run's score, kills, falls and seconds.
    PackedFloat32Array run_info() const
    {
        const float info[] = {float(game.prev == blast::Won), float(game.score), float(game.kills), float(game.deaths),
                              game.elapsed};
        return pack(info, 5);
    }

    // Goes from the high scores to the title screen.
    void close_scores() { game.closeScores(); }

    // What the menus ask for, as in blast::Request. Asking for it clears it.
    int take_request()
    {
        const int asked = game.request;
        game.request = blast::NoRequest;
        return asked;
    }

    static PackedFloat32Array pack(const float* values, int n)
    {
        PackedFloat32Array packed;
        packed.resize(n);
        for (int i = 0; i < n; ++i)
            packed.ptrw()[i] = values[i];
        return packed;
    }

    void set_layered(bool on) { game.layered = on; }

    // Stage (-1 while no stage is on screen), camera, stage clock, the first scenery, actor and HUD
    // commands, how far the scene is moved down, whether the game is running, how dark the sky is, the
    // height and age of the Oni King's cut, how bright lightning makes the sky and where, and how green his
    // second life has turned the night.
    PackedFloat32Array scene_info() const
    {
        const float info[] = {game.hudQuad ? float(game.stage) : -1.f, game.cam, game.world, float(game.worldQuad),
                              float(game.actorQuad), float(game.hudQuad), game.viewDrop() + game.jolt,
                              float(game.mode == blast::Running && !game.devOpen), game.gloom, game.cutY, game.cutAge,
                              game.skyLight(),
                              game.whirlLight() > 0 ? game.x - game.cam : game.sky.age < game.sky.farAge ? game.sky.x - game.cam : game.sky.farX,
                              game.haunt};
        return pack(info, 14);
    }

    // Four values for each ledge: x, y, width and type.
    PackedFloat32Array ledges() const
    {
        float out[blast::maxPlats * 4];
        for (int i = 0; i < game.np; ++i)
        {
            const auto& q = game.plats[i];
            const float ledge[] = {q.x, q.y, q.w, float(q.type)};
            std::copy(ledge, ledge + 4, out + i * 4);
        }
        return pack(out, game.np * 4);
    }

    // Five values for each mark the fight has left: x, y, size, age and kind.
    PackedFloat32Array marks() const
    {
        float out[16 * 5];
        int n = 0;
        for (const auto& q : game.marks)
            if (q.size > 0)
                for (float v : {q.x, q.y, q.size, game.world - q.born, float(q.kind)})
                    out[n++] = v;
        return pack(out, n);
    }

    // Three values for each part of a roof that can fall in: x, width, and 0 while it holds, 1 while it gives
    // way or 2 once it is a hole.
    PackedFloat32Array weak_spots() const
    {
        float out[blast::maxWeak * 3];
        int n = 0;
        for (int i = 0; i < game.nw; ++i)
        {
            const auto& q = game.weak[i];
            for (float v : {q.x, q.w, q.age <= 0 ? 0.f : q.age < blast::crumbleTime ? 1.f : 2.f})
                out[n++] = v;
        }
        return pack(out, n);
    }

    PackedFloat32Array frame_commands() const
    {
        constexpr int stride = 12;
        PackedFloat32Array commands;
        commands.resize(game.count * stride);
        float* output = commands.ptrw();
        for (int i = 0; i < game.count; ++i, output += stride)
        {
            const auto& q = game.list[i];
            output[0] = q.x;
            output[1] = q.y;
            output[2] = q.w;
            output[3] = q.h;
            output[4] = q.rotation;
            output[5] = q.alpha;
            output[6] = float(q.tx);
            output[7] = float(q.ty);
            output[8] = float(q.tw);
            output[9] = float(q.th);
            output[10] = float(q.color);
            output[11] = float(q.sheet);
        }
        return commands;
    }
};

static void register_blast(ModuleInitializationLevel level)
{
    if (level == MODULE_INITIALIZATION_LEVEL_SCENE)
        ClassDB::register_class<BlastCanvas>();
}

static void unregister_blast(ModuleInitializationLevel) {}

extern "C" GDExtensionBool GDE_EXPORT blast_init(GDExtensionInterfaceGetProcAddress get_proc,
                                               GDExtensionClassLibraryPtr library,
                                               GDExtensionInitialization* initialization)
{
    GDExtensionBinding::InitObject init(get_proc, library, initialization);
    init.register_initializer(register_blast);
    init.register_terminator(unregister_blast);
    init.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);
    return init.init();
}
