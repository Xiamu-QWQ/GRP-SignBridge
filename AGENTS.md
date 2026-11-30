# SignBridge repository instructions

This is the COMP2043 GRP Team202606 project. Read README.md, CONTRIBUTING.md and docs/team-workflow.md before editing.

- Work within the requested Issue and group responsibility. Default feature PR target: `develop`; `main` is the release branch.
- Reuse the existing `dist/` web application. `api/` contains the local v2 video translation service and `recognition/` the model adapter/CLI; distinguish verified clip functionality from unimplemented continuous streaming or training. Do not describe a scaffold or fixture as a working recognition model.
- The planned algorithm target is continuous American Sign Language (ASL) video to text with roughly 15-second output latency; see `docs/algorithm-plan.md` and `docs/decisions/DEC-001-continuous-asl-route.md`. Keep the isolated-sign path as a baseline and distinguish the existing v0.1 label contract from the proposed continuous service. The 80-sign vocabulary is a target; report actual coverage separately.
- Changes crossing the Web/data/algorithm boundaries must update the shared contract or decision record and include the affected group in review.
- Keep raw or processed participant footage, consent/signatures, identity mappings, private peer assessments and credentials out of this code repository. User-authorized public Stage-A models/tokenizer and the three locked How2Sign samples belong in `artifacts/stage-a/`, with binaries tracked by Git LFS and identities registered in `recognition/configs/stage-a-assets.json`. On 2026-11-07 the user also authorized `data/public/how2sign-daily/` and then `data/public/how2sign-context/` for public complete-source/context tests, registered in their own manifests with LFS binaries and original English. Preserve old inputs/results when deriving context clips. Other research materials and mutable run outputs use approved external storage. Do not broaden these public-asset exceptions to participant footage.
- Do not upload participant material to external APIs without approval for that specific processing. `.env.example` contains names and placeholders only.
- Do not fabricate approvals, meetings, participants, references, results, tests or completed features. Preserve failed runs and link later reruns.
- Record the actual origin of third-party/adapted code, dependencies, models and media. Follow course rules on permitted assistance and disclosure.
- Use the checks in CONTRIBUTING.md appropriate to the change. Schema tests validate examples, not a live backend or recognition accuracy.
- Do not force-push shared branches, rewrite history, publish the private repository, invite unconfirmed usernames or trigger deployment as part of routine edits.

The small team has limited weekly time. Prefer a clear module boundary, a small PR and reproducible evidence over additional process or infrastructure.

On 2026-11-08 the user explicitly requested a root `test_videoSample/` folder of readable, labelled public ASL test videos. This narrow exception is registered in `test_videoSample/manifest.json`: unchanged published How2Sign sentence files, renamed by their original English meaning, with exact LFS paths and provider hashes. It does not permit participant footage or arbitrary new media in this folder.

On 2026-11-21 the user authorized distributing the two hash-locked inference weights in `artifacts/vocabulary/` through this private GitHub repository. Only the official WLASL checkpoint and the specified ASL-20 team head are covered. Keep participant recordings, per-clip features and training archives external.
