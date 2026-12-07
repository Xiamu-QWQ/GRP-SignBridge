# GRP SignBridge

## Run the complete application

Team members can clone the feature branch that includes project vocabulary recognition and English-to-ASL video generation:

```sh
git clone --branch feat/asl-avatar-video --single-branch https://github.com/Xiamu-QWQ/GRP-SignBridge.git
cd GRP-SignBridge
npm run setup
npm run studio
```

**[Open the local Studio](http://127.0.0.1:4174/#/studio)** · [Setup on a new computer](docs/team-quickstart.md) · [System architecture](docs/architecture.md) · [14 everyday ASL test videos](test_videoSample/README.md)

Import a public ASL clip or record yourself signing, then select **Translate video** to get an English translation. The setup command downloads the WLASL base weights and the team's ASL-20 weights from this private repository and prepares the models for sentence translation and vocabulary recognition. See [Vocabulary model setup and test results](docs/project-vocabulary.md).

Before your first run, install **Node.js 20 or later (22 recommended), Python 3.12, Git, Git LFS, and curl**. Access to the private repository requires an authorized GitHub account. On each computer, `npm run setup` creates a separate Python environment outside the checkout, installs frontend and backend dependencies, pulls the required Git LFS models and samples, and prepares the pinned Uni-Sign source and verifies hashes. It also downloads and verifies the pinned 2D ASL pose library and stores it in the local runtime directory outside the checkout.

The installed pose library contains 1,918 motions. Setup adds the `HUNGRY` motion bundled with this branch to the same library. To try it, enter `I am hungry` in **Text → Video**. See [motion sources and terms of use](recognition/avatar_poses/README.md).

> The vocabulary branch builds on the sentence translation Studio in `feat/asl-web-video-workflow`. Start the service before opening the local link. If the port differs, use the URL printed in the terminal. The Python models require the backend to be running.

| Command or workflow | What it does |
| --- | --- |
| `npm run setup` | Installs the full environment using the model and test asset versions pinned by the repository. |
| `npm run doctor` | Checks the Python version, model and API dependencies, model hashes, pinned source, and FFmpeg. |
| `npm run test:local` | Runs the local backend if needed and verifies full English outputs using real public ASL clips. It stops any temporary service it started. |
| `npm run studio` | Starts the web app and API, then opens the browser. Keep the terminal running. |
| Import a video | Select **Import a video**, choose an MP4 named by its English meaning from `test_videoSample/`, and select **Translate video**. |
| Record with a camera | Select **Record with camera**, use the preview to adjust framing, and select **Start recording**. After the three-second countdown and recording, select **Save recording**, trim the video, select **Use this clip**, and then select **Translate video**. |
| `npm run web` | Serves the static site on port 4173 without the recognition service. |

The assets needed for a first run total about 2.6 GB. Allow at least 10 GB of free disk space. All Git LFS assets, including historical samples, total about 3.85 GB and can be fetched separately with `git lfs pull`. Inference uses the CPU by default. Recordings are limited to 60 seconds, and clips submitted for sentence translation are limited to 30 seconds. The setup has been tested on macOS. Setup paths are provided for Windows and Linux, with testing on those platforms still pending.

---

SignBridge is the COMP2043 Software Engineering Group Project for Team202606. The main goal is to translate continuous American Sign Language (ASL) video into English in segments for users to review and confirm, with an initial latency target of about 15 seconds. See the [algorithm implementation plan](docs/algorithm-plan.md). The isolated-sign pipeline remains a baseline, and the v0.1 interface defines a label-based contract. Full-clip translation is available in the local web app. Automatic segmentation of continuous video and live subtitles are still planned. The target vocabulary is 80 words. Actual coverage is documented in the dataset, model, and independent test records.

[Private GitHub repository](https://github.com/Xiamu-QWQ/GRP-SignBridge) · Supervisor: Kian Ming Lim

## Contributing

1. Read the [contribution guide](CONTRIBUTING.md) and the [team workflow](docs/team-workflow.md).
2. Pick a small, verifiable task from Issues and create a short-lived branch from `develop`.
3. Agree on the [requirements](docs/requirements.md), [API contract](docs/api-contract.md), and [data guidelines](data/README.md) with the relevant team members.
4. Submit the implementation, documentation, and verification results in a pull request. Ask another team member to review it before integration.
5. Use the [meeting template](docs/meetings/TEMPLATE.md) for Friday supervisor meetings and record the decisions and action items.

New members can start with the [team onboarding and Git guide](docs/groups/README.md) and choose the guide that fits their work. All collaborators have the same repository access and can work across groups.

See the [documentation index](docs/README.md) and the [team roster and access notes](docs/team-roster.md).

## Implementation status

| Area | Status |
| --- | --- |
| Project website | Project, team, and progress pages, responsive layouts, and reading preferences are implemented. |
| Studio video-to-text | Video import, recording with a three-second countdown, saving and trimming clips, translation review, and text chat are connected to the local ASL models. The Studio uses the team's latest blue `dist/` interface. |
| Studio text-to-video | Short English inputs can be rendered locally as 2D ASL avatar MP4s. See the [setup and interface notes](docs/decisions/DEC-004-local-asl-avatar.md). |
| Data specifications, manifests, and splits | Templates, public datasets, and a recognition experiment on 20 classes using team-collected data are available. The 80-word vocabulary is a future target. |
| Prediction contract | The v0.1 label draft is retained, and the v2 API for full-clip translation is implemented. See the [video translation API](docs/video-translation-api.md). |
| Models, training, and inference | How2Sign sentence translation and the 20-class vocabulary model share the Studio's recording and import workflow. Automatic segmentation of continuous video is pending. |
| Automated checks | Repository, web, and contract checks are in place. See [Checks and records](#checks-and-records). |

Describe recognition coverage using verified results. Scripts and fixtures illustrate behavior, and 80 words is the project target. Participant recording and external processing depend on the approvals actually in place.

## Repository layout

```text
dist/                  Group 1: static website and Studio
server.mjs             Same-origin web/API launcher; static preview uses scripts/serve-web.mjs
test_videoSample/      Public ASL clips named by English meaning, ready to import into the Studio
api/                   Groups 1 and 3: v2 HTTP service, queue, trimming, cancellation, and temporary media cleanup
data/                  Group 2: vocabulary, manifests, sources, splits, and quality checks
recognition/           Group 3: ASL file CLI, persistent models, vocabulary training, and evaluation
contracts/             Groups 1 and 3: shared schemas and hand-written examples
tests/                 Module, contract, and repository regression tests
docs/                  Requirements, architecture, meetings, experiments, tests, decisions, and reports
.github/               CI, Issue and PR templates, review responsibilities, and intended branch protection settings
```

## Run the existing website

Follow the [video Studio setup guide](docs/web-video-workflow.md) to prepare the Stage A environment and install `api/requirements.txt`. With Node.js 22 (minimum 20), run:

```sh
npm start
```

Open `http://127.0.0.1:4173` in your browser. The site requires a local HTTP server and runs without installing npm dependencies.

| Page | Route |
| --- | --- |
| Home | `#/` |
| Project | `#/project` |
| Two-way Studio | `#/studio` |
| Milestones | `#/progress` |
| Team | `#/team` |

The Studio supports importing a video or recording one after a camera preview and a three-second countdown. After saving a recording, users can trim it manually. Selecting **Translate video** sends the clip to the local ASL backend. Users can edit and confirm the result before adding it to the conversation. Temporary media is deleted when a job ends, and text results expire from server memory after 15 minutes. Leaving the page releases the camera. Studio messages are stored in the current page and cleared when the user leaves or refreshes it. Export them first if needed.

For a static preview, run `npm run web`. Uploading `dist/` to the university server serves the static pages. Full translation requires a Python backend and a suitable same-origin HTTPS deployment. The university server, Sites, and localhost are separate environments. See the [deployment guide](DEPLOYMENT.md). Deployment is manual.

## Checks and records

```sh
npm run check
npm test
python3 scripts/check_repository.py
python3 -m unittest discover -s tests/repository -v
```

For contract tests, install the Python development dependencies as described in [CONTRIBUTING](CONTRIBUTING.md#首次使用), then run:

```sh
python3 -m unittest discover -s tests/contracts -v
```

The CI jobs `Web checks`, `Repository checks`, and `Contract checks` report the results of their respective automated checks. Live API operation, ASL correctness, model accuracy, and ethics compliance each require separate evidence. See [QA](QA.md) for manual browser checks. Use the [test template](docs/testing/README.md) and the [experiment template](docs/experiments/README.md) for new records.

## Branches and data

`main` is the stable release branch, and `develop` is the integration branch. `team/web`, `team/data`, and `team/ai-api` are starting points for the three groups. Create short-lived task branches from `develop`, merge them into `develop` after review, and integrate release milestones into `main`.

The current account plan does not support enforced branch protection for this private repository. The team follows its review process and uses CI checks. See the [repository administration notes](docs/repository-admin.md).

Keep raw and processed participant videos, identity mappings, signed documents, confidential peer assessments, and API keys outside the code repository. The authorized public assets include [Stage A models and samples](artifacts/stage-a/README.md), [earlier everyday ASL clips](data/public/how2sign-daily/README.md), and [full source clips and multi-sentence context samples](data/public/how2sign-context/README.md). Git LFS tracks the binaries. Current testing prioritizes full passages, with shorter clips retained for comparison. See the [repository architecture](docs/architecture.md) and the [algorithm code walkthrough](docs/code-flow.md). Access and withdrawal for other materials follow the [data governance policy](docs/data-governance.md).

## Attribution and course submission

The team members are Zhihan Yao, Zheyu Wang, Shuyi Li, Zhinan Zheng, Yunxi Dong, and Chongji Zhao. Individual contributions are documented through each member's work and records.

See [NOTICE](NOTICE.md) and [asset sources](ASSETS.md) for third-party and AI-assisted material. Source code and research materials retain their applicable licensing terms. Organize the report, formal minutes, and test appendices according to the [assessment evidence guide](docs/assessment-evidence.md). Submit assessed coursework through Moodle.
