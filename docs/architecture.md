# Shared architecture and invariants

The repository has one raw archive and two language outputs. Its source history derives from Chinese main; both old projects remain independently preserved. Repository owner/name are injected at website build time from `GITHUB_REPOSITORY`.

## Boundaries

- `ai/config.py`: reads public settings; checks only credential presence/format.
- `ai/deepseek.py`: one provider adapter using the already-tested OpenAI SDK. No generic provider or forced-tool fallback. JSON output retains raw final content for field recovery; reasoning traces never enter published data or checkpoints.
- `ai/structured_output.py`: validates five fields, retains accepted strings, performs up to three invocations total, and stops on provider exceptions. Legacy tool argument/Pydantic extraction remains supported for reusable recovery tests.
- `ai/enhance.py`: content checks and sequential batches. 401/403 cannot leave a large pending queue. A content service failure or positive rejection stops publication instead of silently removing a paper. Checkpoints are separate from the final file.
- `ai/recover.py` and `ai/reuse.py`: exact-ID or date-range repairs and complete-summary reuse keyed by normalized ID, exact abstract and language. Conflicting requested fields fail closed; manifest provenance records source filenames and hashes. Atomic checkpoint snapshots retain inherited fields across repeated interruptions. Raw archived abstracts must match enhanced records. Healthy lines and existing valid fields are immutable; target metadata, order and IDs are preserved.
- `daily_arxiv/crawl.py` and the spider: full listing selection, history exclusions before metadata calls, actual-page-length pagination, metadata and ID-set verification, atomic output.
- `scripts/stage_daily.py`: append new rows to published bytes, update the full file inventory, render Markdown, and stage a manifest. Persist every completed paper and preserve inherited completed/partial fields before another request.
- `scripts/resume_artifact.py`: validate artifact selector syntax and local request/language/model/prompt/source bindings, and reuse the exact backfill raw snapshot. It does not query GitHub to prove the originating repository or workflow; the operator must perform the checks preserved in the archived workflow before downloading and resuming. Downloaded paths must stay within the artifact directory; legacy shared Markdown manifests are explicitly rejected rather than silently converted; archived results remain readable.
- `scripts/apply_staged.py`: verify all candidate/source hashes and byte-preservation invariants before changing a separate data checkout. A failed operation is not committed/pushed automatically. Multi-file disk writes are not a filesystem transaction; inspect an interrupted checkout before retrying.
- `scripts/build_site.py`: copy the explicit static-file allowlist and render public repository/language settings and password-hash configuration in a new output directory. Local authenticated previews and Pages use this same build; generated files never enter the source branch.
- `scripts/check.sh`: shared local/CI checks for the lockfile, Python/Ruff, Node, shell syntax, site builds, active workflows and diff whitespace. Tools and locked dependencies are prepared separately; checks run offline without installing them.

## Completeness boundaries

Recent crawling covers the selected categories' official recent announcement window, normally five announcement days. It does not claim complete historical coverage after arbitrarily long outages. The dated October 20 inventory supports that specific backfill after the window has expired. An optional exact-ID subset supports a one-paper live check; coverage records the inventory, published IDs, selected IDs and remaining IDs. Discovery, per-language completion and per-recipient notification are separate states. A later cross-list/version does not trigger new discovery or duplicate mail; pending post-baseline languages are retried even when crawling finds no new IDs. Historical missing translations are not automatically generated.

The inventory has 91 unique IDs. Both original October 20 archives had 59, missing 32 externally cross-listed papers. A default recent catch-up can also discover unpublished papers on other dates; the archived backfill procedure limits selection to that reviewed inventory. Its dated workflow is no longer an active Actions entrypoint.

## Workflow boundaries

Five workflow files remain active: Daily, Tests, Deploy website, Refresh researcher highlights and Maintenance. Maintenance retains `release-check.yml` and exposes only `browser`, `crawl`, single-paper `ai`, `smtp-auth` and fixed-scope `recipient-mail`. Read-only browser/auth jobs receive only their needed credentials; production data operations require the write gate, with separate AI and email gates. Daily requires both `ENABLE_DAILY` and `ENABLE_DATA_WRITES`.

The three retired workflow definitions are preserved byte for byte in [workflow-archive](workflow-archive/README.md). Historical recovery remains a separate CLI audit, explicit generation, candidate verification and reviewed publication process. The operator verifies the original GitHub repository and exact workflow path; metadata-only reuse additionally requires a successful audit run. Local request/hash validation remains mandatory after download. Sourced partial checkpoints and accepted paid results survive workflow consolidation.

## Configuration and model limits

On 2026-12-17, the [official model list](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/) mapped `deepseek-flash` to DeepSeek-V4.1-Flash-1214. The alias follows DeepSeek's updates. The [V4.1 Flash announcement](https://api-docs.deepseek.com/zh-cn/news/news260910/) reports higher benchmark performance than V4 Pro. Those benchmarks do not measure the quality of bilingual physics summaries.

The shared TOML profile enables thinking with `reasoning_effort=max`. The 393,216-token limit (384K) covers reasoning and final output together. The model provides the 1M context window automatically. Requests leave `top_p` at its default of 1.0. In thinking mode, DeepSeek ignores `temperature`, `frequency_penalty` and `presence_penalty`. The read timeout remains 1,800 seconds. Authentication and provider errors stop the batch after any applicable SDK retries.

## Academic summaries and recovery

The system message defines the language, evidence rules and annotated JSON output format. Each card requests one sentence. The four detail fields retain reported methods, controls, quantitative comparisons, uncertainties and limits where available. The user message carries the full abstract in a JSON record. Only eligible English requests include a title for keyword selection. The pipeline does not fetch the full paper or use search tools for generation.

A repair keeps the abstract intact and includes accepted values in a separate `retained_fields` object. The system message names the missing fields. The application preserves accepted values even if a repair tries to change them. An empty final response, refusal or truncated generation blocks publication. Reasoning stays out of the saved record.

Alongside the source file hashes, `prompt_sha256` binds rendered initial and repair messages using fixed placeholders for both languages. The `english_topics` digest also covers the keyword instructions and title. Before switching profiles or prompts, inspect `data/ai-checkpoints/English.json` and `data/ai-checkpoints/Chinese.json` on the data branch. Empty daily checkpoints initialize with the new provenance. Any incompatible saved record stops that language before paid requests. Preserve the checkpoint and resolve it under the original configuration and prompts. Published records stay unchanged.

Sources: [model limits](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/), [release log](https://api-docs.deepseek.com/zh-cn/updates/), [thinking](https://api-docs.deepseek.com/zh-cn/guides/thinking_mode/), [JSON output](https://api-docs.deepseek.com/zh-cn/guides/json_mode/), [Chat API](https://api-docs.deepseek.com/zh-cn/api/create-chat-completion/), [GitHub Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Bilingual data and notifications

`migrate_history.py` scans immutable source trees rather than old inventories. It unions normalized IDs per date (Chinese order, then English-only), fails on conflicting metadata or healthy same-language duplicates, and retains enhanced JSONL and renamed Markdown bytes. The manifest contains source commits, file hashes, day counts, availability and target hashes. `data/pipeline-state.json` stores the migration baseline and post-cutover discoveries. `data/notification-state.json` stores frozen discovery eligibility and per-recipient delivery state.

`bilingual_daily.py` stages verified raw data or one language independently. Its checkpoint reuse binds normalized ID, exact abstract/source record, language, model profile and prompt hashes. A failed language saves accepted progress and does not prevent another language. Raw records, language files and `DATE_LANGUAGE.md` have distinct paths. `apply_staged.py` verifies all paths and source/candidate hashes before any writes; multi-file disk writes are recoverable, not a filesystem transaction.

`daily_update.py` adds a frozen recipient/match cohort and public index to the raw stage, publishes it before mail, and commits accepted language stages independently. `publish_data.py` permits only generated paths, refuses local/unexpected origins, checks current remote data HEAD, then commits/pushes without force. All workflows that access shared data use `arxiv-data` concurrency. `researchers.yml` refreshes the index only; it never enqueues historical email.

`researchers.py` normalizes case, Unicode, spaces and abbreviation dots without fuzzy/substring rules. The public index records identity, original author, reliability and basis and binds researcher configuration plus effective categories. Both UI and notifications consume this backend matching rule. UI joins selected AI by normalized ID and exact abstract to raw papers; stale index digests are not trusted. Personal preferences use a repository namespace with nondestructive fallback to old keys; authentication retains separate repository keys.

`notifications.py` freezes the discovery cohort once, even when no names match. Only reliable matches enqueue. Stable recipient ID + normalized paper ID deduplicates versions/cross-lists/languages. Sending state is durably published before SMTP; explicit rejection can retry within bounds, while disconnect/unknown acceptance or post-send persistence failure becomes uncertain. A recovered sending state also becomes uncertain. Resolve a digest only after checking evidence. SMTP does not guarantee exactly-once delivery. Notifications run before AI and their failure is reported after independent AI saving.
