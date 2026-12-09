# Savage Wind lab (fork-only): the live-reload second-screen companion.
#   nix build --impure --expr '(import <nixpkgs> {}).callPackage ./companion/package.nix {}'
# winit (Wayland) and FemtoVG (OpenGL ES through libglvnd) open their libraries with dlopen;
# they go on the binary's RUNPATH so the store path runs as it is.
{ lib, rustPlatform, patchelf, pkg-config, wayland, libglvnd, libxkbcommon, fontconfig }:
let
  runtimeLibraries = [ wayland libglvnd libxkbcommon fontconfig.lib ];
in
rustPlatform.buildRustPackage {
  pname = "botw-companion";
  version = "0.1.0";
  src = lib.fileset.toSource {
    root = ./.;
    fileset = lib.fileset.unions [ ./Cargo.toml ./Cargo.lock ./src ];
  };
  cargoLock.lockFile = ./Cargo.lock;
  nativeBuildInputs = [ patchelf pkg-config ];
  buildInputs = [ fontconfig ];
  doCheck = false;
  postFixup = ''
    patchelf --add-rpath "${lib.makeLibraryPath runtimeLibraries}" "$out/bin/botw-companion"
  '';
  meta.mainProgram = "botw-companion";
}
