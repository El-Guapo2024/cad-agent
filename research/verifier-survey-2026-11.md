# Who else verifies CAD like a compiler? (survey, 2026-11-29)

Asked by Juan: "is there a way to compile CAD or verify CAD, the way EE has ERC/DRC or Lean checks proofs", with
stress, motion, joints, connectivity, thermal and looks tests. A web survey (search results, most pages not read in
full; "unconfirmed" marks what wasn't checked at the source).

## Commercial (GUI tools, one check each, per vendor)

- SolidWorks Interference Detection: part collisions in an assembly; can ignore press fits and fasteners
  (help.solidworks.com, c_Interference_Detection).
- SolidWorks Motion Studies: interference over a motion's frames: the nearest commercial "sweep through travel".
- SolidWorks Design Checker: rule checks on documents, including mate errors and interference.
- DFMXpress / DFMPro (HCL, Geometric): rule-based manufacturability (wall thickness, draft, undercuts); DFMPro's rules
  are customisable and it plugs into SolidWorks, Creo, NX and CATIA.
- NX Check-Mate (model-quality rules), aPriori (cost / DFM): unconfirmed from sources.

## Open source (CI for code-CAD: geometry only)

- ocp-action (Yeicor): GitHub Action that builds CadQuery/build123d models and publishes a viewer.
- SynthCAD (BenCaunt): build123d with CI running tests and producing interference/inspection reports.
- argus-diff, caddiff: STEP diffs (mass, interference, visual change) for pull requests.
- build123d-mcp: an MCP server with previews and its own tests.
- Research code: MuJoCo collision / gravity-stability tests of articulated assets; Timor (URDF from an assembly graph,
  FCL collisions).

## AI CAD agents with a verifier in the loop

- CADCodeVerify / CADPrompt (ICLR 2025, arXiv 2410.05340): a VLM renders its CadQuery and checks the picture.
- Self-improving CAD agents with FEA feedback (arXiv 2605.17448) and Physics-in-the-Loop (arXiv 2605.19717):
  CalculiX results fed back to the generator.
- Zoo.dev Zookeeper: an agent for KCL with geometry inspection tools.
- None ships a reusable assertion suite a person runs on their own design.

## What nobody seems to do (and cad-agent does)

- One declarative requirements file (spec.toml) driving every kind of check, with one PASS / FAIL / UNCHECKED report.
- Connectivity ("every part held"), motion sweeps over travel, FEA and heat in the same gate.
- Thermal checks as assertions: rated temperatures near heat (`[[heat]]`), wall temperature and heat loss
  (`[[wall_heat]]`, new), and thermal growth closing gaps (`[[expansion]]`, new). Not found anywhere else.

## Worth copying

1. SynthCAD's CI shape: on every push, run the checks and attach the report and renders as artifacts.
2. caddiff / argus-diff: a machine-readable manifest and a rendered diff on the pull request.
3. SolidWorks' "ignore expected interferences" is our ALLOW_CONTACT; its motion study is our sweep.
4. The FEA-feedback loop (arXiv 2605.17448): structured FEA pass/fail as the agent's feedback.
5. DFMPro-style per-process rule presets with severities.

## Built from this (2026-11-29)

- `[[profile]]`: a lumped board ridden through the zones; a row per paste limit and the band of belt speeds that
  meets all of them.
- `[[wall_heat]] fea = true`: Gmsh + CalculiX steady heat beside the 1-D model (a closed cube: FEA 190 W, shape factor
  about 200, 1-D 260; the face centre 62.5 C all three ways). It found what the 1-D model cannot: the slots' lips.
- `[[frame]]`: 3-D beam elements on the catalog's measured T-slot sections, held to Roark.
- `.github/workflows/projects.yml`: `cad verify` per project with Gmsh and CalculiX, verdicts kept as artifacts and the
  open rows in the run summary (item 1 above). On pull requests and by hand only, until the Actions minutes are OK'd.
