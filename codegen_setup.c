/* Title config for psxrecomp/host/psxrecomp_codegen_host.
 * Wired only when the build opts into -DPSX_SETUP_WIZARD=ON. */

#include "codegen_setup.h"

#include "psxrecomp_codegen_host.h"

/* Two programs, one per disc, from one project (CMakeLists.txt): codegen_setup_gt_mode.c sets GT2_DISC to 2 and includes this file. */
#ifndef GT2_DISC
#define GT2_DISC 1
#endif

static const PsxrecompCodegenHostConfig kCodegenConfig = {
#if GT2_DISC == 2
    .display_name = "Gran Turismo 2 - Gran Turismo Mode",
    .seed_cfg_relpath = "Gran_Turismo_2_GT_Mode.game.toml",
    .game_toml_relpath = "Gran_Turismo_2_GT_Mode.game.toml",
    .gen_marker_relpath = "generated-disc2/SCES_123.80_dispatch.c",
    .cmake_target = "psx-runtime-gt-mode",
    .exe_basename = "Gran_Turismo_2_GT_Mode",
#else
    .display_name = "Gran Turismo 2 - Arcade Mode",
    .seed_cfg_relpath = "game.toml",
    .game_toml_relpath = "game.toml",
    .gen_marker_relpath = "generated/SCES_023.80_dispatch.c",
    .cmake_target = "psx-runtime",
    .exe_basename = "Gran_Turismo_2_Arcade",
#endif
    .project_root_env = "GRAN_TURISMO_2_PROJECT_ROOT",
    .build_dir_env = "GRAN_TURISMO_2_BUILD_DIR",
    .force_setup_env = "GRAN_TURISMO_2_FORCE_SETUP",
    .psxrecomp_cli_relpath = "psxrecomp/psxrecomp_cli.py",
    .build_dir_name = "build-release",
    .prepare_note =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C, then cmake --build. The product lives under "
        "build-release/; reopening this setup exe forwards there.",
    .prepare_note_windows =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C, then quits and rebuilds via a helper. Afterward, "
        "this setup exe forwards to build-release/ (bios, mods, settings).",
    .prepare_note_no_cmake =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C. Rebuild into build-release/, then relaunch this "
        "setup exe (it forwards to the product build).",
};

void psx_game_codegen_setup_apply(RecompLauncherCGameInfo* gi) {
    psxrecomp_codegen_host_apply(gi, &kCodegenConfig);
}

void psx_game_codegen_relaunch_or_exit(const char* disc_path) {
    psxrecomp_codegen_host_relaunch_or_exit(disc_path);
}

void psx_game_codegen_forward_if_built(int argc, char** argv) {
    psxrecomp_codegen_host_forward_if_built(&kCodegenConfig, argc, argv);
}

