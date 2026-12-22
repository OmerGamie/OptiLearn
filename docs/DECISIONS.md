# Decisions

## 19 December 2026 · P1.1

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Prove the examples while keeping the first decision unspoiled | Embed precomputed output in hidden markup, or keep evidence outside the web view | Only the bounded Python reference and reviewer notes contain results. The practice preview echoes a choice. It cannot yet grade, save or resume. |
| Preserve pointer relationships in independent runs | Reuse a list or copy a factor value into both variants, or rebuild each run’s memory | Each run constructs its own buffer and points at a distinct cell or its own first cell. Small tuple snapshots cost little at eight readings and expose the dependency. |
| Keep the C examples consistent and legible | Maintain two HTML copies, or highlight one fixed listing | Pygments adds a runtime dependency. The browser test compares the rendered text with the file and the master. Only display is in scope. |
| Keep setup reproducible | Use an unpinned install, or lock dependencies and export a pip fallback | Use uv.lock and a generated requirements-dev.txt. Refresh both together. Browser tests require a separate Chromium download and permission to use loopback. |
| Support a delayed browser script | Submit a native form by default, or expose controls after handlers are ready | The preview waits for its local module and offers a reload path. This avoids sending choices in a URL. JavaScript is needed to confirm. |

## 19 December 2026 · P1.2

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Protect the first response across reloads and competing tabs | Browser state or a transactional server record | SQLite serialises updates for a session and mission. One active attempt keeps replay simple. Reset discards the old choices. |
| Keep the reasoning visible during review | Persist free text with consent or hold it for the page lifetime | Validate transiently, store only structured choices and render the reason with textContent. A reload loses the text and rules out later human review. |
| Prevent early answers and duplicate steps | Preload all steps or render the authorised step after each save | Return server-rendered fragments. A retry can recover after a dropped response. Each transition requires a local request. |
| Keep a source checkout usable independently | Require authoring notes or test against the shipped listing | Include the app, tests, locks, reviewer docs and selected synthetic evidence. Keep local briefs, handoffs and design material separate. The additional brief comparison runs only where available. |

## 19 December 2026 · P1.3

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Continue existing A attempts and prevent mixed replays | Replace the schema or keep one row per mission | Use the existing schema. B exists only after advancing from a finished A. Lock and update the pair together. The flow has a fixed order. |
| Let visitors investigate within three minutes | Editable arrays or a small set of prepared examples | Render the main input, a single reading and zero readings after commitment. Native radio groups step through Python snapshots without another request. The demo covers only a subset of valid inputs. |
| Show the learner’s rule and compare both decisions | Save raw text or retain it for the page lifetime | Persist completion only. Key reasons by attempt and revision for the summary. Reload retains choices but loses reasons, the rule and the selected trace position. |

## 19 December 2026 · P2.1

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Check intermediate states without changing the listing | Instrument copies of the loops or replay prefixes of the compiled listing | Replay lengths 0 through n with independent fresh storage. Extra work is small at eight readings. This depends on the specific loop bounds and reconstructs source-level operands. |
| Reject invalid native data | Parse arbitrary output or compare a single canonical transcript | Compare every byte against the independent Python result. This catches changes to any field and requires both sides to keep the same format. |
| Keep progress through a failed check | Block investigation or label the entire view as Python only | Stop native calls for that render, show a fixed explanation and retry on the next render. A developer must rebuild the ignored executable after C changes. |

## 19 December 2026 · P2.2

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Keep the timing tied to inspectable machine code | Time prefix replay, instrument the listing or link a separate driver | Emit assembly at -O2, assemble it directly and call it across a translation unit boundary with LTO disabled. This includes call overhead but keeps trace reconstruction and checks out of the interval. |
| Choose a reproducible workload | Time tiny teaching arrays or batch a fixed larger input | Reset independent 64 KiB buffers per batch, calibrate both and alternate 20 pairs. This measures repeated updates with warm data. Batch lengths can vary between runs. |
| Offer immediate, honest feedback | Time on the web server or serve a reviewed sample | Show one pinned capture only at the checked A debrief. Preserve the noisy first run and its exact assembly. Updating it requires reviewing the numbers and annotations together. B and failed checks get no comparison. |

## 20 December 2026 · P3.1

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Distinguish reasoning from memorising that overlap fails | Repeat the practice split or vary when the source is overwritten | Both transfer forms use overlap throughout. Reverse the traversal relative to the source cell. This makes order informative but cannot guarantee equal difficulty. |
| Keep items inspectable without disclosing solutions | Serve a preview or keep the bank independent of the practice server | Each item reads the checked-in C listing also compiled by the developer harness. Keep membership unordered and keys separate. Delivery and order balancing remain future work. |
| Preserve missing evidence | Give absent work zero or leave components unscored | Only a supplied choice gets automatic credit. A reason-presence flag distinguishes missing reasoning from pending review without storing prose. The primary mean requires both complete task totals, so exclusions need reporting. |

## 20 December 2026 · P3.2

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Keep the same question after a retry without saving prose | Recompute on reload, retain the reason or save a fixed ID | Commit the versioned ID with the first choices. The ID can suggest a broad topic. Older rows retain their neutral question. |
| Provide comparable response opportunities | Add a chat box or use the existing keep or revise action | Both selectors share one untimed review and the same controls. A keep indicates a choice only. It does not establish that the learner reasoned through the question. |
| Keep selectors away from grades and unaided tasks | Expose a prompt endpoint or guard the existing transition | Check the server-owned practice mission and stage before selection and resumption. Pass only the first reason to a selector and accept only eligible bank wording. Conservative rules can miss useful cues. |
| Inspect rule decisions without handling user data | Serve diagnostics in the app or generate a separate page | Render a local HTML file from fixed synthetic examples. It needs regeneration after changes and exposes no learner data or route. |

## 20 December 2026 · P3.3

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Learn a question choice locally with a small synthetic set | Add a training stack or implement a small linear classifier | Use standard-library TF-IDF and full-batch softmax regression. The fitted JSON is small and reproducible. Word order, negation and unseen vocabulary remain weaknesses. |
| Avoid giving credit for abstaining on difficult examples | Score only predictions made or include neutral outcomes | Use all held-out texts for both selectors. Count neutral as a miss and report coverage separately. The four-topic test does not measure when abstention is educationally preferable. |
| Preserve review across retries and missing builds | Rerun selection, switch to rules or retain the original question and metadata | Keep rules as default and make the trained selector opt-in. Pin the reviewed model bytes. Fall back to neutral if unavailable. Save only the version, score if computed and a bounded reason code with the existing ID. This adds derived data and requires a new review for changed builds. |

## 20 December 2026 · P4.1

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Reproduce a pair without disrupting existing sessions | Replace snapshots or keep an event history alongside them | Write both atomically and verify replay from JSON. Version 1 snapshots expand into marked recovery events. Original times and unknown selectors cannot be inferred. |
| Keep reasons private across retries and tabs | Always save them, or require an explicit, scoped permission | Default off. A revision check gates a separate reason column for personal exports. Withdrawal clears both missions but preserves choices. Previously downloaded copies remain outside the app. |
| Preserve trace provenance without holding the write lock during C checks | Compute inside the transaction or attach the first checked view afterwards | Update the matching event once after checks. A failed or interrupted render may lack a reference. Deletion and replay cannot be undone by a late write. |
| Keep exports useful with spreadsheet-like text | Omit free text from CSV or encode each authorised cell | Prefix a JSON string with literal letters. Standard CSV parsing then yields a text cell, even for leading operators or control characters. JSON is the canonical replay format. |
| Keep synthetic records separate | Put examples into the practice database or generate offline | Fixed IDs and times in labelled, reproducible files under the ignored build directory. There is no web import, allocation or study activity. |

## 20 December 2026 · P4.2

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Rehearse two conditions without changing free practice | Extend personal exports or isolate the dry run | Use a separate cookie, file and versioned records. Reuse the pair transition and lab, including the checked trace. A browser with an active rehearsal must finish or withdraw before resuming ordinary practice. |
| Prevent reassignment and balance unfamiliar cases | Draw on each visit or save one reproducible schedule | Allocate under a write lock in blocks of eight. Persist both the assignment and exact order. Full blocks balance the three factors. Small or incomplete cohorts can be imbalanced and the schedule is predictable. |
| Check delayed eligibility in minutes | Wait for wall time or simulate days | Only the waiting state can advance its labelled clock. Day 20 exercises denial. Day 21 permits follow-up or explicit absence. This tests access logic only. |
| Avoid contamination of unaided responses | Hide lab elements or deliver only one public item | A dedicated template receives the current public item. The server checks the phase and single-use step before writes. This cannot prevent looking at local files or a separate browser. |
| Preserve independent judgements | Expose scores in a shared view or separate offline packets | Export only permitted synthetic prose with random codes after closure. Two immutable originals precede any consensus. Prose can still disclose context. File access and independent work require operator discipline. |

## 20 December 2026 · P4.3

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Make a report reproducible without exposing rehearsal records | Serve a live cohort or generate fixed examples | Four deterministic examples drive HTML and JSON. A separate offline command can read local synthetic aggregates. The web report intentionally never updates from saved sessions. |
| Show attrition without double counting | Count every gap or assign one primary exclusion | Use ordered reasons for each incomplete learner. Preserve individual gaps in fictional rows. Show extreme bounds alongside complete-case results. |
| Preserve scoring and agreement | Use consensus throughout or retain paired originals | Share the final-mark rule with offline scoring. Use originals for agreement, including unresolved differences. Very small or constant samples limit interpretation. |

## 20 December 2026 · P5.1

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Show timing variability in a narrow debrief | Median bars or quartile intervals | Draw the middle half of each sample and its median on a common labelled time scale. Retain an accessible table. Equal-looking intervals cannot establish equivalence. |
| Keep C readable on phones | Shrink all code or control breaks | Insert visual breaks between function parameters on narrow displays. Keep source text and indentation intact. Code regions remain keyboard scrollable at smaller widths. |
| Keep progress and recovery available while saving | Disable the whole page or separate status from the busy form | Move focus to a visible status outside the inert controls. Provide a recovery link after an uncertain save. Confirm state by reloading before repeating an assessment. |
| Recheck accessibility offline | Ship an audit dependency or run a separate checker | Browser tests exercise semantics and block external traffic. The optional pinned axe script runs only in the test browser. Real assistive technology and user testing remain separate. |

## 22 December 2026 · P5.2

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Distinguish actual compilers | Rely on the name cc or select the compiler throughout | Use one CC executable for all build steps and compare its identity with the manifest. Separate Linux jobs expose differences that aliases on the Mac conceal. |
| Reproduce the locked setup | Maintain a second pin list or export the lock with hashes | Compare the pip export byte for byte using a pinned uv release. Updating the lock requires updating the larger export too. |
| Prevent retained copies on reopen | Trust existing SQLite settings or restore private defaults | Both stores enforce owner-only file permissions on POSIX and require rollback journalling at startup. They keep separate files, schemas and permissions for saving text. This offers no protection against backups or another process running as the same user. |
| Measure report reflow reliably | Delay by a fixed interval or wait for page load | Wait for report navigation and stylesheet loading before measuring. The original width and focus assertions remain in force. |

## 22 December 2026 · P6.1

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Attribute the research rationale accurately | Treat the literature as evidence of efficacy or explain its scope | Link each precedent to a design choice and name what the original work cannot answer here. The future hypothesis is explicit and remains untested. |
| Interpret review evidence consistently | Treat a submitted mark as final or require two independent originals | Preserve the existing two-reviewer rule and distinguish disputed, pending and unavailable marks. Fewer fictional pairs qualify, and the worksheet shows how exclusions affect interpretation. |
| Separate three comparisons | Collapse results into a single success measure or preserve their units | Report synthetic label selection, unaided score arithmetic and C timing separately. The offline rules comparator differs from the proposed fixed-reflection control. |
| Check reproducibility without reading private data | Reuse saved runs or work from published synthetic rows and a local A run | Recompute from the mixed example and raw time pairs. Fresh timings stay local and no hardware-dependent ranking is required. |

## 22 December 2026 · P6.2

| Problem | Alternatives | Decision and trade-off |
| --- | --- | --- |
| Deliver the exact reviewed files while changes remain local | Package the directory, archive the last commit or list the source files explicitly | Use the tracked path list plus three named additions and verify each file against its working copy. The ZIP excludes private material and Git history. A checksum beside it detects corruption but cannot establish authorship. |
| Present the prototype in three minutes | Require C or rehearse both supported paths | Show the historical plot only after native agreement. In fallback, use the same pause to explain why timing is unavailable. The script checks pacing with invented inputs. Human completion time is unknown. |
