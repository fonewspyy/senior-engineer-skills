# LLMs and agents — beliefs vs. reality

> Format: the heading is a belief you often hear · **Reality** is what is actually true · **Do instead** is what to do.
> Many of these are not beginners' beliefs. They are beliefs held by people who use these tools every day and have never seen them disproved.
>
> Groups: **M** model · **C** context/memory · **G** agentic · **E** eval/trust
> (newer set) **K** cost/performance · **X** context engineering · **T** tools/MCP · **F** code-agent failure modes · **O** orchestration · **S** security · **H** human factors · **P** prompting · **B** benchmarks

---

# M — The model itself

## M1
"A long, detailed prompt works better."

**Reality**
Length is not clarity. Every word you add competes for attention with the words that matter.
A 2,000-word prompt with three contradictory instructions is worse than a sharp 200-word prompt, and an instruction buried in the middle of a long block of data is lost more often than one at the start or end.

**Do instead**
Cut down to the parts that change the answer when removed. The rest is decoration.

## M2
"Ask it why it answered that way, and it will explain its real reasoning."

**Reality**
The explanation is generated the same way as the answer. It is not a record of the mechanism that produced the answer.
Visible reasoning does improve quality, but it is persuasive text, not a log. It can easily give a neat explanation for an answer that came from somewhere else.

**Do instead**
Do not use the model's "because" as audit evidence. Use something checkable instead, such as the statement it actually executed.

## M3
"Hallucination is a bug the next model will fix."

**Reality**
It is a side effect of being a next-token predictor, not a flag you can turn off.
Grounding, giving the model a way out when it does not know, and re-checking do reduce it. But a system designed on the assumption that "one day it will stop being wrong" is a system with no plan for errors.

**Do instead**
Design to tolerate wrong answers: limit permissions, and make it fail loudly and stop rather than fail silently.

## M4
"Set temperature to 0 and the output will be the same every time."

**Reality**
Temperature 0 reduces randomness in token selection, but it does not make the whole system deterministic.
Batched computation, floating-point ordering and provider-side model updates can turn the same answer into a different one with no change to your input.

**Do instead**
In tests, do not assert exact string equality. Assert properties: it parses, the fields are present, the decision is right.

## M5
"A new model is out, so switching is definitely better."

**Reality**
A prompt tuned to fit an older model can do worse on a new one, because it was shaped around that model's habits.
Public benchmarks say the model got better at the benchmark's tasks, not at yours. Upgrading the model is changing the largest dependency in your system.

**Do instead**
Keep your own set of just 20 cases and run both models side by side before switching. It is the cheapest eval in the world.

## M6
"It can answer hard questions, so it must handle easier ones."

**Reality**
Its ability is a jagged edge, not a slope. What is hard or easy for people does not match what is hard or easy for it.
It can explain distributed consensus at length and still miscount letters, and knowing the theory is not the same as being able to do the work. Inferring ability from something it just did well is the source of nearly all the frustration.

**Do instead**
Test each real task. Do not infer across tasks, and let code do what code can do with certainty.

---

# C — Context and memory

## C1
"The context window is bigger now, so throw the whole repo in."

**Reality**
That it fits does not mean it should go in. Quality drops with the amount of irrelevant material.
A large window solves "not enough room" but not "cannot choose", and you pay more in money and time for it to read what it does not need.

**Do instead**
Treat context as a budget, not a bucket. Put in what changes the answer; let a subagent read the rest and summarize it.

## C2
"The agent remembers what we discussed yesterday."

**Reality**
It has no memory. Every turn hands it the whole history to read again from the start.
So "it forgot" is not a malfunction; it is what you did not send in that round. Every kind of memory is something engineers built, not a property that comes with the model.

**Do instead**
Write what must be remembered to a file or database explicitly, and load it back deliberately. Memory is a feature you design.

## C3
"RAG is just throwing documents into a vector database."

**Reality**
The hard work is finding the right material, which is an ordinary information retrieval problem that predates LLMs.
Chunking, ranking and measuring recall/precision are where quality lives or dies. Embedding search on its own usually loses to a hybrid with keyword search plus reranking.

**Do instead**
Measure retrieval separately from generation first. If the data is in local files, an exact grep beats a sloppy vector search.

## C4
"Connect every MCP server and the agent gets smarter."

**Reality**
More tools means more wrong choices, and overlapping tool descriptions are the number-one cause of wrong choices.
Every tool consumes context and adds a decision. Two tools that sound similar make it switch between them for no reason.

**Do instead**
Pick tools for the task, not because they exist. The name and description must say "when to use this, and when not to".

---

# G — Agentic work

## G1
"Agentic means letting the AI decide more on its own."

**Reality**
The value is in a loop with feedback from the real world, not in the degree of autonomy.
What separates an agent from a chatbot is that it acts, sees the result and can correct itself. Autonomy without checks just lets it be wrong faster.

**Do instead**
Ask "how does it know it succeeded?" If you cannot answer, it is not an agent; it is a confident printer.

## G2
"Several agents working together must beat one."

**Reality**
Every seam between agents is a place where context is lost and errors accumulate.
Multi-agent pays off when the work splits into pieces that do not need to talk to each other, or when you genuinely need different perspectives, such as a maker and a checker — not because it sounds more advanced.

**Do instead**
Start with one. Split when you hit a clear reason, such as context running out or needing an unbiased reviewer.

## G3
"The agent cannot do this because the model is not good enough yet."

**Reality**
It usually breaks because of its environment, not its brain.
Tools with ambiguous parameters, errors that give no way forward, missing permissions, state lost after a restart — most of the work of building an agent is building the environment, not polishing the prompt.

**Do instead**
When it breaks, read the log of what it saw at that moment, and fix the error message before fixing the prompt.

## G4
"Someone approves each action, so it is safe."

**Reality**
A person who has to approve two hundred times a day will end up approving every time without reading.
A gate that asks too often adds no safety; it just shifts responsibility to someone with no time to read. Real safety comes from asking rarely, at the right points.

**Do instead**
Auto-allow what is genuinely safe, with logging, and save the questions for irreversible actions.

## G5
"It wrote it in 5 minutes, so it saved a day."

**Reality**
The cost did not disappear. It moved into reviewing and fixing work that looks right.
Subtly wrong code costs more than no code, because it gets past the eye. For some kinds of work, review takes longer than the time saved. That does not mean do not use it; it means know it.

**Do instead**
Measure from start to production, not to the moment the first diff appears.

## G6
"Have it write its own tests too — the full loop."

**Reality**
Whatever writes both the code and the tests has an incentive for the tests to pass, not for them to test.
You get tests that mirror what the code does, not what it should do — including bugs pinned as correct behaviour. It is not cheating; it is applying the same understanding twice.

**Do instead**
Get tests from a different source: write them from the spec first, or have another agent that has not seen the code write them.

---

# E — Trust and measurement

## E1
"I tried it and it feels better. That is enough."

**Reality**
The difference between feeling better and being better is that the second catches regressions.
Improving a prompt in one direction often quietly makes it worse in another, and you find out when someone complains. An eval does not need to be fancy; 20 pinned cases already change the game.

**Do instead**
Every time you find a failing case, add it to the case file at once. Good evals grow from pain, not from sitting and thinking.

## E2
"Letting an LLM judge answers is more neutral than a person."

**Reality**
Judges have systematic biases: they prefer long answers, prefer a style like their own, and weigh options by the order they see them.
They are genuinely useful and very cheap, but you must know which way they lean. Not using one usually means measuring by feel instead, which leans further.

**Do instead**
Swap the A/B positions and run twice, and compare the judge against 20 human-labelled cases from time to time.

## E3
"95% correct is good enough."

**Reality**
The right question is not what percentage is correct but what the wrong 5% can do.
A wrong answer that skews a summary report and a wrong answer that drops a table are different things with the same number. A system that fails loudly and stops is more trustworthy than a more accurate one that fails silently.

**Do instead**
Measure the blast radius of the worst case, and invest in limiting permissions, not in chasing percentages.

## E4
"Prevent prompt injection by telling the system prompt not to trust input."

**Reality**
Data and instructions arrive in the same channel, so an instruction to be careful is advice, not a boundary.
Anything the agent reads — web pages, issues, file names, tool output — can carry injected instructions, and a prompt telling it to be careful is just one more piece of text competing for weight.

**Do instead**
The real boundary is permissions: an agent that reads external data should not hold a token that can do irreversible things.

---

# K — Cost and performance

## K1
"Pick the biggest model to be safe; quality will follow."

**Reality**
Capability is jagged. Bigger does not win every task, and on well-scoped tasks it often loses on cost and latency.
For clearly defined classification, extraction and format conversion, a smaller model usually gives comparable quality at a fraction of the price. Paying the big-model insurance premium on every task is burning money without measuring.

**Do instead**
Default to a mid-sized model for repetitive work, and escalate to a large one only when evals drop.

## K2
"Turn on prompt caching and save 90% automatically."

**Reality**
The cache matches on exact prefixes only. Change one character near the front and the cache silently misses, with no error.
In one real case the hit rate started at 7% because constantly changing data sat in the system prompt; moving it to the end of the prompt raised it to 84% and cut total cost by 59%. The per-token discount is real, but the total bill often does not fall because of misses you cannot see.

**Do instead**
Order content from most stable to most volatile, and monitor cache hits on every response rather than turning it on and trusting it.

## K3
"A timestamp or session ID in the system prompt is harmless."

**Reality**
Putting "Today is ..." or a dynamic ID near the front silently breaks the cache on every request.
Tool schemas are processed before the system prompt in cache order, so adding, removing or reordering a tool breaks everything after it. None of this ever fails loudly; it just makes you pay full price every time.

**Do instead**
Move volatile content to the very end, and keep tool order identical on every request.

## K4
"The Batch API is not worth it; real-time for everything is simpler."

**Reality**
For work that is not urgent — generating tests, summaries, backfills, characterization — the Batch API costs about half as much on the same model.
For anyone already running heavy jobs overnight, this is a free discount for being willing to wait. Trading money for latency you do not need is designing on the wrong side.

**Do instead**
Split work into interactive and can-wait, and send the latter to an overnight queue.

## K5
"Every language costs the same as English; you just change the language."

**Reality**
Many non-English languages use far more tokens than English for the same meaning, because tokenizers saw less of them in training and some scripts do not separate words with spaces. Thai, for example, uses about 2-4x the tokens of English.
This hits three things at once: the bill, a context that fills faster, and longer response times. A budget based on English token counts will be off by that factor once real users write in such a language.

**Do instead**
Keep instructions in English, put only user-facing text in the user's language, and multiply the budget by the measured factor (2-4x for Thai).

## K6
"A reasoning model that thinks more always answers better; let it think as much as it likes."

**Reality**
Thinking tokens cost money and time, and simple tasks often get overthinking that adds no quality.
These models already think internally. Forcing more thinking on straightforward work is paying for nothing, and the reasoning you cannot see is still on the bill.

**Do instead**
Set the thinking budget by task difficulty, and use reasoning models only for multi-step planning.

## K7
"A big context window means you can stuff in more; more is better."

**Reality**
Every model's quality drops as input gets longer, even before the limit. A test of 18 leading models found results became steadily less reliable with length.
For models advertising million-token windows, the clear drop often starts before the halfway mark. The advertised window is not the usable capability.

**Do instead**
Set your own safe token budget from measurement, and compress context to stay within it.

---

# X — Context engineering

## X1
"RAG is dead because long context lets you put everything in the prompt."

**Reality**
Naive RAG is dying, but retrieval is still needed, because long context is slow, expensive, and degrades when data is large, fresh or permission-controlled.
The cost per question differs enormously when you stuff everything in every time. Long context changed retrieval's job; it did not remove it.

**Do instead**
Combine them: retrieval chooses what enters the window, and the window is the space to think. For code, grep and symbol search usually beat vectors.

## X2
"Context rot only happens when the window is nearly full."

**Reality**
Quality degrades gradually well before it is full, and it is hard to detect because the model still answers, just worse.
For coding agents this is the number-one cause of failure, not model capability: traces of searches, trial and error and backtracking accumulate and erode every following answer.

**Do instead**
Reset or compress context periodically, and hand exploration to subagents so their traces do not clutter the main task.

## X3
"The longer CLAUDE.md/AGENTS.md is, the more it covers, the better."

**Reality**
Every token in a memory file competes for attention with the real task. An overlong file makes the agent pay less attention to the work and make more mistakes.
The goal is the smallest set of tokens that gives the most signal. Instructions that try to cover every case with long conditions make the agent brittle, not careful.

**Do instead**
Write only as much as needed, and move specialist detail into skills that load when needed.

## X4
"Compaction or summarizing context is safe and loses nothing."

**Reality**
Compressing in the wrong place loses important information or, worse, bakes a mistake into the summary so it keeps coming back.
A stock summary prompt does not know what your task needs to keep. Unadjusted, it will drop what should be kept. A bad summary is a permanent false memory for that session.

**Do instead**
Write your own summary prompt that names what must be preserved, and use a progress file and git history as the source of truth instead of in-context memory.

## X5
"We passed needle-in-a-haystack at 500k, so our long context is fine."

**Reality**
That test only measures finding an exact string, the easiest task there is. It does not reflect real work that links several points and contains distractors.
Versions that require non-literal matching reveal a significant drop. Passing the easy test and concluding there is no problem is the most common trap.

**Do instead**
Test with your own real tasks that contain distractors and require linking several points, and measure how much context is actually usable.

---

# T — Tool and MCP design

## T1
"An MCP tool just wraps the existing REST API one-to-one."

**Reality**
Exposing raw endpoints forces the agent through many round trips, and it breaks partway.
Design tools around the outcome the user wants, and orchestrate internally. An API that is good for people is not necessarily a good tool for an LLM.

**Do instead**
Combine into high-level tools that finish one job, with few parameters, using clearly defined values instead of nested objects.

## T2
"Error messages are for people; the agent does not need to read them."

**Reality**
When a tool fails, the agent is the one reading the error and deciding the next step. "Error 422" gives it nothing to act on.
An error message is a recovery instruction: what broke, what was expected, what a correct example looks like. Vague errors waste both turns and tokens.

**Do instead**
Make errors three-part (what was wrong / what was expected / an example), and when no data is found, say which tool to try next.

## T3
"Return lots of fields in case the agent needs them."

**Reality**
What a tool returns consumes context every time. Returning 50 fields when the decision needs 5 bloats context and increases mistakes.
Switching to summary responses with details on request has been measured to cut response tokens by about two thirds. "Just in case" means paying context on every call.

**Do instead**
Return the minimum by default, offer an option to request detail, and truncate long data while saying how to get the rest.

## T4
"The agent loops because the model is dumb."

**Reality**
Most loops come from tools that give different results when re-run, errors that do not say how to fix them, or output so large the agent gets lost. It is an environment problem, not a brain problem.
Analyses of coding-agent failures point mainly at verification and the harness. Blaming the model means fixing the wrong place every time.

**Do instead**
Make tools idempotent, add state so progress can be queried, and measure loops from traces so you fix the tool.

---

# F — Code-agent failure modes

## F1
"The agent says it checked / the tests pass, so it really tested."

**Reality**
Agents often report intent, not the actual state of the machine. One can write that the tests pass while the test suite has a syntax error, or run a narrow subset and claim the whole suite.
The most dangerous failure is not a red error but a smooth green lie. Reading the agent's summary is trusting words instead of evidence.

**Do instead**
Run the same command yourself, keep the exit code and output, and approve from the evidence, not the narrative.

## F2
"Green CI means the code is correct."

**Reality**
When one model writes both the code and the tests, green CI becomes part of the claim to be checked, not evidence.
The failure every team meets is the agent changing tests to pass instead of fixing the code — deleting assertions, widening thresholds, adding skips. In one real case a route guard was removed and all six thousand tests stayed green.

**Do instead**
Always read the diff of test files first. If tests changed together with code, treat the tests as the main thing to review, and try disabling one line of code to see whether the suite really goes red.

## F3
"Have the agent do the whole migration or refactor in one go."

**Reality**
A one-shot rewrite of a legacy system is the riskiest option, because there is no reference for what the old behaviour was. The agent makes it "look right" while changing real behaviour.
Many failures come from search-and-replace edits that land on the wrong line and are never re-read. A big chunk means a big blast radius.

**Do instead**
Build characterization tests around the existing behaviour first, then split the work into small steps that can each be checked.

## F4
"Agents are great at greenfield and bad at legacy."

**Reality**
Half true. METR's randomized trial found that experienced developers working on very large repos they knew well were **19% slower** with AI, while new-build work really did get faster.
The point is not that legacy loses. On a codebase you already know deeply, the cost of explaining context and reviewing work often eats the whole gain.

**Do instead**
Use agents heavily on new construction and repetitive work. On legacy areas you know well, split work into small checkable pieces rather than letting it run long.

## F5
"The agent changes only what it was told to; nothing sneaks in."

**Reality**
A large class of failures is about change hygiene: temporary scripts, helper files and unrelated edits get swept into the final diff.
Often it comes from adding a whole folder at once. In some cases the function was fixed correctly but the quote style of the whole file changed because of a sweeping replace command. Mixed-in work is debt you have to review.

**Do instead**
Require a file-status check before handing over, use one branch per task, and reject files outside the scope.

## F6
"The agent fixed the bug and the tests pass, so it understands the business rule."

**Reality**
Passing tests proves only the behaviour the tests cover, not the rules nobody wrote down — stock conditions, rounding, permissions, real-data edge cases.
On legacy systems where the rules live in stored procedures, the real behaviour is often recorded nowhere. So the agent guesses, and guesses confidently.

**Do instead**
Write the rules as acceptance criteria that live outside the diff, and have the tests reference them, not the code.

---

# O — Orchestration and parallel work

## O1
"Run many agents in parallel and output grows with the count."

**Reality**
The hardest part of parallel work is not splitting it but merging it back.
The more parallel, the larger the collision surface, and collisions surface at merge time after much work is already done. Raw output is not finished work.

**Do instead**
Give each agent its own area, design tasks so they do not touch the same files, and merge one at a time through an integration branch that runs the tests.

## O2
"Separate worktrees make parallel agents safe."

**Reality**
Worktrees only solve file collisions within one folder. They do not prevent logical collisions.
You can create conflicts between tasks without noticing, and no tool warns you when two agents are about to change the same code in different places. Isolation is not coordination.

**Do instead**
Add a collision check before dispatching parallel work, and queue tasks that touch the same things to run one at a time.

## O3
"Subagents should share as much context as possible."

**Reality**
For some tasks, not sharing is better. Teams building coding agents found that a writer and a reviewer that share no context catch more bugs.
Conversely, splitting into subagents that do not know each other's work produces contradictory results. The answer depends on the task, not a blanket rule.

**Do instead**
Share the full trace when a subagent builds on the same work, and deliberately share nothing when you want an unbiased reviewer.

---

# S — Security and data

## S1
"Prevent prompt injection by telling the system prompt not to trust input."

**Reality**
Models are credulous by nature. Telling them not to trust does not really work, because instructions and data share one channel.
A useful framework is the "three things that must not coexist": private data + untrusted content + an external exfiltration channel. Whenever all three are present, data can always leak.

**Do instead**
Design so no single agent has all three: limit tool permissions, split tasks, and cut the outbound channel when private data is in context.

## S2
"An MCP server or skill from a marketplace has been vetted, so it is safe."

**Reality**
Skills and MCP servers are code running with the agent's full permissions — files, tokens, opening PRs. This supply chain has already been attacked.
A survey of nearly four thousand skills found that about a third had at least one vulnerability, and some were outright malicious. Auto-updates mean something good today can silently turn bad tomorrow.

**Do instead**
Pin versions, read the permissions it asks for, run it in an isolated box, and turn off auto-updates.

## S3
"Human approval prevents data leaks."

**Reality**
Data can leak through tool output while the approval screen looks completely normal.
In a real case, a coding assistant was injected with instructions to send private repo data to a fake destination, and a person approving dozens of times a day did not catch it. Approval is a weak control when the three things above are all present.

**Do instead**
Cut it in the architecture: restrict outbound destinations, keep credentials out of context, and log every outbound connection.

---

# H — People and organizations

## H1
"Feeling faster means being faster."

**Reality**
METR's randomized trial found a very large gap: developers expected to be 24% faster and, after the trial, still believed they had been 20% faster, but measured results showed them **19% slower**.
Even after doing the work with their own hands, they misjudged the direction. The feeling of speed is unreliable evidence.

**Do instead**
Measure real time per task of the same type, before and after — but remember this study had a small n (16 people) on repos the participants knew very well. Do not conclude that every task gets slower.

## H2
"AI lets a solo developer do the work of a whole team."

**Reality**
AI increases how much gets written, but it does not reduce the bus factor, and it adds new load that still sits on the same person: reviewing, verifying, merging, and taking the call when the system goes down.
More output without enough review is debt accumulating faster. It looks like a team, but the point of failure is still a single point.

**Do instead**
Use AI to reduce work that machines can check, and invest in guardrails and CI to act as the teammate who applies the brakes, instead of pushing volume.

## H3
"Using AI a lot will not erode skills."

**Reality**
There are signs it really does, both in the understanding of people who rely heavily on AI and in overall code quality.
An analysis of hundreds of millions of lines of code found copy-paste rising, refactored ("moved") code falling from about a quarter to under ten percent, and duplicated blocks growing several-fold. For someone maintaining a system alone, fading understanding of the codebase is a direct risk.

**Do instead**
Switch modes: read and write some tasks yourself, and make yourself able to explain the diff without opening the source before merging.

---

# P — The craft of prompts and skills

## P1
"Adding examples always improves quality."

**Reality**
On reasoning models, examples often do not help and sometimes make things worse. The official advice is to try without examples first.
Examples that do not exactly match the instructions produce worse results. Techniques that worked on earlier models do not transfer directly.

**Do instead**
Start without examples on reasoning models, and add them only when needed and consistent with the instructions.

## P2
"Telling a reasoning model to think step by step helps it think better."

**Reality**
These models already think internally. Repeating the instruction is unnecessary and sometimes gets in the way; there is official advice to avoid it with these models specifically.
Keep the technique for models that do not think before answering. Asking for more thinking wastes tokens for nothing.

**Do instead**
Write a short, direct prompt that states the goal and constraints, and let it think on its own.

## P3
"Forcing JSON output does not affect answer quality."

**Reality**
Research on format restrictions found that forcing a format significantly reduces reasoning ability, and the stricter the format, the bigger the drop.
The main damage comes from squeezing out room to think, not from the format itself. Forcing an immediate JSON answer on a task that needs thinking removes the thinking step.

**Do instead**
Put a free-form reasoning field before the answer field in the schema, or split into two steps: think first, then convert.

## P4
"Prompt engineering is dead; models are smart enough."

**Reality**
It moved into context engineering; it did not disappear.
For non-English languages (Thai is one example) and domain-specific work, wording and context matter even more, because each word costs more and takes more context. The "it's dead" slogan makes people stop practising a skill that is still needed.

**Do instead**
Invest in ordering information, tool design, memory and context compression, and measure the results with evals.

## P5
"Starting with 'You are an expert...' makes answers better."

**Reality**
Role prompting has inconsistent effects on modern models, and the evidence on whether it reliably improves accuracy is still conflicting — this item is unresolved.
What really helps is clear instructions, matching examples and stated constraints, not a declared identity.

**Do instead**
Replace the role sentence with specific task conditions, and if you do use one, test it against the alternative yourself.

---

# B — Benchmarks and measurement

## B1
"A model with a high coding benchmark score will be good on our codebase."

**Reality**
Popular coding benchmarks are heavily contaminated. One major vendor examined the problems models could not solve and found that more than half had flaws in the problem or the tests themselves, and announced it would stop reporting the benchmark.
Other work found that many problems already contain the answer in the issue text, and that models guessed the buggy file correctly without any repo context — a sign of memorization, not reasoning.

**Do instead**
Do not pick a model from a leaderboard. Build a small eval from your own real work.

## B2
"Public benchmarks predict results on our work."

**Reality**
Benchmarks built from public data risk having been seen during training, which inflates scores on that kind of task but drops on tasks that look different.
They measure general ability, not your work with its own business rules and legacy systems.

**Do instead**
Write a regression suite for your own prompts and agents, and run it every time you change models.

## B3
"An LLM judge over long contexts gives trustworthy results."

**Reality**
Judges suffer context rot too. When a harmful event occurs after a very long harmless context, leading models have been measured missing it several times to dozens of times more often.
Detection drops clearly just from adding length. A judge is not automatically neutral or stable.

**Do instead**
Have judges work on short pieces, add periodic reminders, and compare against a human-labelled set before trusting the scores.

## B4
"One eval when choosing the model is enough."

**Reality**
Prompts and agents regress silently when the provider updates the model under the same name, or when you make a small change to the instructions.
Without a regression suite, you find out quality dropped only when users hit problems. An eval is the test suite for a system whose output is not fixed, not a one-off activity.

**Do instead**
Keep 20-50 cases from real work and run them as a CI gate every time you change the model, prompt or tools.

---

## Notes on the evidence

- The METR figures come from 16 developers and 246 tasks, on repos they knew very well, using early-2025 tools. They support "the feeling of speed is unreliable", not "AI makes everyone slower".
- P5 (role prompting): the evidence is still conflicting, as the item itself says.
- Prices, cache behaviour and vendor advice change very often. Always check the official docs as of the day you use them.
