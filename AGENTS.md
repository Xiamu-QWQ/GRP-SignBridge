# SignBridge repository instructions

This is the COMP2043 GRP Team202606 project. Read README.md, CONTRIBUTING.md and docs/team-workflow.md before editing.

- Work within the requested Issue and group responsibility. Default feature PR target: `develop`; `main` is the release branch.
- Reuse the existing `dist/` web application. `api/` and `recognition/` are implementation boundaries, not completed services. Do not describe a scaffold or fixture as a working recognition model.
- The immediate scope is one complete ASL sign in a video returning a label. The 80-sign vocabulary is a target; report actual coverage separately.
- Changes crossing the Web/data/algorithm boundaries must update the shared contract or decision record and include the affected group in review.
- Keep raw or processed participant footage, consent/signatures, identity mappings, private peer assessments, model weights and credentials out of this code repository. Use approved restricted storage and versioned manifests.
- Do not upload participant material to external APIs without approval for that specific processing. `.env.example` contains names and placeholders only.
- Do not fabricate approvals, meetings, participants, references, results, tests or completed features. Preserve failed runs and link later reruns.
- Record the actual origin of third-party/adapted code, dependencies, models and media. Follow course rules on permitted assistance and disclosure.
- Use the checks in CONTRIBUTING.md appropriate to the change. Schema tests validate examples, not a live backend or recognition accuracy.
- Do not force-push shared branches, rewrite history, publish the private repository, invite unconfirmed usernames or trigger deployment as part of routine edits.

The small team has limited weekly time. Prefer a clear module boundary, a small PR and reproducible evidence over additional process or infrastructure.
