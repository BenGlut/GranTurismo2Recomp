# Gran Turismo 2 (Europe (PAL), SCES-02380): self-compile setup host on the kit framework.
# The game C comes from the player's own disc (psxrecomp_cli.py generate) and is never committed.
cmake_minimum_required(VERSION 3.20)
set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/psxrecomp" CACHE PATH "Path to psxrecomp")
if(NOT EXISTS "${PSXRECOMP_ROOT}/runtime/runtime.cmake")
    message(FATAL_ERROR "psxrecomp is missing. Run: git submodule update --init --recursive")
endif()

project(Gran_Turismo_2 LANGUAGES C CXX)

set(PSX_SETUP_WIZARD ON CACHE BOOL
    "First-run setup wizard + Generate & rebuild in the launcher" FORCE)
# Without this the launcher does not make the HD pack: the switch goes on and nothing happens. Our only preparer, gt2_hd_textures.cpp, uses no
# window, OpenGL or main-thread service.
set(PSX_LAUNCHER_MOD_COMMIT_WORKER_SAFE ON CACHE BOOL
    "Run mod preparation on the launcher's worker, with progress" FORCE)
include("${PSXRECOMP_ROOT}/runtime/runtime.cmake")

# A program for players leaves out the engine's diagnostic histories: up to 600 MB of memory, filled little by little while the game runs.
# Set after runtime.cmake, whose release mode wants every BIOS translated already, which a setup kit cannot have. For development: -DPSX_BUILD_MODE=quick.
if(NOT PSX_BUILD_MODE AND NOT PSX_DEBUG_TOOLS)
    set(PSX_BUILD_MODE release)
endif()

# Two programs from one project, one per disc: Arcade Mode (game.toml) and Gran Turismo Mode (its config is named after its program, which is how
# the runtime finds it). They share the build folder, the settings and the saves: psxrecomp docs/config_schema.md, "Several programs in one set".
# A player may own one disc, and always builds one program at a time: that build asks for the game's C (PSXRECOMP_REQUIRE_GAME_C), so a program whose disc
# was not read yet is left out of it. With no C at all, both stay, and the framework's own error says what is missing.
file(GLOB _gt2_read "${CMAKE_CURRENT_SOURCE_DIR}/generated/*_dispatch.c" "${CMAKE_CURRENT_SOURCE_DIR}/generated-disc2/*_dispatch.c")
# HD textures made from the player's disc (gt2.hd-textures): it runs tools/assets/gt2_hdpack.py with the Python that builds the game.
find_package(Python3 COMPONENTS Interpreter)
function(gt2_program target exe title config out boot recipe setup)
    if(PSXRECOMP_REQUIRE_GAME_C AND _gt2_read AND NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${out}/${boot}_dispatch.c")
        message(STATUS "Gran Turismo 2: ${exe} is left out, its disc was not read yet")
        return()
    endif()
    set(_overlays GAME_OVERLAY_PROFILE "${CMAKE_CURRENT_SOURCE_DIR}/${recipe}" GAME_OVERLAY_STATIC_C "${CMAKE_CURRENT_SOURCE_DIR}/${out}/overlays_static.c")
    psxrecomp_add_game_runtime(${target}
        PRELOADED_MODS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/mods/preloaded"
        ENABLE_SETUP_WIZARD
        TCP_DEBUG_RELEASE       # opens no port by itself: only PSX_DEBUG_SERVER=1 or the TCP Debug Server mod, for the tests of a kit
        WINDOW_TITLE "${title}"
        EXE_NAME "${exe}"
        DEFAULT_GAME_CONFIG_PATH "${config}"
        MAX_PLAYERS 2
        APP_ICON "${CMAKE_CURRENT_SOURCE_DIR}/assets/psxrecomp.ico"
        # The overlay entries must stay before CODEGEN_SETUP_SOURCES (multi-value).
        ${_overlays}
        GEN_MARKER "${out}/${boot}_dispatch.c"
        GEN_FULL_GLOB "${out}/${boot}_full_*.c"
        CODEGEN_SETUP_SOURCES "${CMAKE_CURRENT_SOURCE_DIR}/${setup}"
    )
    target_sources(${target} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/gt2_hd_textures.cpp")
    if(boot STREQUAL "SCES_123.80")
        target_compile_definitions(${target} PRIVATE GT2_GT_MODE=1)
    endif()
    foreach(_cfg ${config} game_options.toml)
        add_custom_command(TARGET ${target} POST_BUILD
            COMMAND ${CMAKE_COMMAND} -E copy_if_different
                "${CMAKE_CURRENT_SOURCE_DIR}/${_cfg}" "$<TARGET_FILE_DIR:${target}>/${_cfg}"
            VERBATIM)
    endforeach()
endfunction()

set_source_files_properties("${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/gt2_hd_textures.cpp" PROPERTIES
    COMPILE_DEFINITIONS "GT2_PYTHON=\"${Python3_EXECUTABLE}\";GT2_SOURCE_DIR=\"${CMAKE_CURRENT_SOURCE_DIR}\"")
gt2_program(psx-runtime Gran_Turismo_2_Arcade "Gran Turismo 2 - Arcade Mode"
    game.toml generated SCES_023.80 aot/overlays.json codegen_setup.c)
gt2_program(psx-runtime-gt-mode Gran_Turismo_2_GT_Mode "Gran Turismo 2 - Gran Turismo Mode"
    Gran_Turismo_2_GT_Mode.game.toml generated-disc2 SCES_123.80 aot/overlays-disc2.json codegen_setup_gt_mode.c)
