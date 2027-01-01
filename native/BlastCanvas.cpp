#include <cmath>
#include "Paint.h"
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
        ClassDB::bind_method(D_METHOD("advance", "seconds", "held", "pressed", "mouse"), &BlastCanvas::advance);
        ClassDB::bind_method(D_METHOD("sound_flags"), &BlastCanvas::sound_flags);
        ClassDB::bind_method(D_METHOD("wants_fullscreen"), &BlastCanvas::wants_fullscreen);
    }

public:
    int advance(double seconds, int held, int pressed, Vector2 mouse)
    {
        game.update(static_cast<float>(seconds), held, pressed, mouse.x, mouse.y);
        game.render();
        // The open dev menu counts as a pause, so the mouse pointer is visible on it.
        return game.devOpen ? blast::Paused : game.mode;
    }

    int sound_flags()
    {
        int flags = game.sounds | (game.muted ? 65536 : 0) | (game.quiet ? 131072 : 0);
        game.sounds = 0;
        return flags;
    }

    bool wants_fullscreen()
    {
        const bool requested = game.fullscreen;
        game.fullscreen = false;
        return requested;
    }

    // Stage (-1 while no stage is on screen), camera, stage clock, and the first world and HUD commands.
    PackedFloat32Array scene_info() const
    {
        PackedFloat32Array info;
        info.resize(5);
        float* output = info.ptrw();
        output[0] = game.hudQuad ? float(game.stage) : -1.f;
        output[1] = game.cam;
        output[2] = game.world;
        output[3] = float(game.worldQuad);
        output[4] = float(game.hudQuad);
        return info;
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
