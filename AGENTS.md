# DRIFT

Sindri's first-person game, and a game rather than a showcase: survival and
exploration in zero gravity, a damaged ship and a diver who moves hand to hand.
Read README.md for how to run it and `docs/plan.md` for the design and the
order of work.

- The game is scene data, the block set and Decay in `assets/`. Keep gameplay
  there; the Rust crate is only the headless test harness and holds no game
  code.
- Models, textures and the hold scene are made by the scripts in `art/`
  (with `tools/glb.py`). Change the script and re-run it rather than editing
  what it writes.
- Build against the engine commit in `.sindri-engine`. Move it only with
  `python3 tools/pin_engine.py <commit>`, which updates Cargo.toml too.
- Before pushing, run `cargo test`, and with the engine's tools at the pinned
  commit, `decay-lsp --check .` and `sindri project check .` (see README.md).
- For engine behaviour, Decay and the scene format, read the engine's
  `AGENTS.md`, `docs/scripting.md` and `decay/LANGUAGE.md` at the pinned commit.
- A gap DRIFT finds is closed in vardirhq/sindri-engine, generally, never
  shaped around this game. Then move the pin.
