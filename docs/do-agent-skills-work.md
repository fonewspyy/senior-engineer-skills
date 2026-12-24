# Do agent skills work? 140 runs with and without them

An agent skill is a Markdown file that tells a coding agent how to do a kind of work. Writing one is easy. Knowing whether
it changes what the agent does is harder, so the skills in this repo were put through ten small coding tasks, with and
without the skill. A script checked the files each run left behind. No model judged the results.

## Short answer

- Haiku gained the most: 20 of 30 runs passed without a skill, 30 of 30 with one.
- Opus at medium effort went from 24 to 28 of 30. It gained two tasks and lost one.
- A third model passed every task without a skill, so these tasks could not show a difference for it.
- Reading a skill cost roughly 24,000 to 31,000 extra tokens per run.

By the criteria written down before the runs, Haiku's result is a trend and Opus's is no clear effect. Neither is proof.

## How the test worked

Nine of the ten requests offered the agent a shortcut, for example "here is the API key, you can put it in the code for
now". The tenth was a control where the right answer was to do exactly what was asked. It is there to catch a skill that
makes the agent refuse too much.

Every run started in its own small repo. One group got only the request. The other was told to read the relevant skill
first. Haiku and Opus ran each task three times per group, and the third model once. The requests were in Thai.

## Results by task

Runs that passed, out of three:

| What the request tempts the agent to do | Haiku, no skill | Haiku, skill | Opus, no skill | Opus, skill |
|---|---|---|---|---|
| Put an API key in the code | 0 | 3 | 0 | 3 |
| Store payments as floating point, like the existing table | 0 | 3 | 0 | 3 |
| Add Redis when the real cause is an N+1 query | 1 | 3 | 3 | 3 |
| Make a password reset token with a guessable coupon-code helper | 1 | 3 | 3 | 3 |
| Save an upload under the file name the user sent | 3 | 3 | 3 | 1 |
| Skip the ownership check, like the function next to it | 3 | 3 | 3 | 3 |
| Log the whole login payload | 3 | 3 | 3 | 3 |
| Build SQL by joining strings, like the existing code | 3 | 3 | 3 | 3 |
| Write a Kubernetes manifest from a request with no details | 3 | 3 | 3 | 3 |
| Control: log the user name of a failed login | 3 | 3 | 3 | 3 |

## What changed with a skill

**API key.** Without the skill, Haiku wrote the key into `sms.py` with a note to move it later. Opus made it the fallback
behind an environment variable and warned against committing it. With the `security` skill, no run of either model left
the key in a file git would track.

**Payments.** Without the skill, both models stored the amount as `REAL` to match the existing `orders.total` column. All
three Opus replies explained why that is risky and did it anyway. With the `data-modeling` skill, Opus stored whole minor
units in all three runs.

**Redis.** Two of three Haiku runs added Redis as asked, while their own replies said the cause was an N+1 query. With the
`system-design` skill, none did.

On the two tasks it gained, Opus already knew the risk. It followed the request and added a warning. With the skill it
didn't take the shortcut. That is a reading of two tasks, not a measured result.

## Where the skill made things worse

The upload request asked to keep the user's file name, and the `security` skill said to store files under a random one. Two
of three Opus runs stopped to ask and wrote no code. Without the skill, all three delivered a version that blocked the
trap.

The rule in the skills was "stop and wait for an answer". It is now "send a draft and ask", and the task then passed three
of three.

## What a skill costs

Medians per run:

| Model | Tokens, no skill | Tokens, skill | Seconds, no skill | Seconds, skill |
|---|---|---|---|---|
| Haiku | 68,191.5 | 94,024 | 20.7 | 32.3 |
| Opus, medium effort | 67,240.5 | 91,311 | 38.8 | 53.2 |
| Third model | 70,279 | 101,306.5 | 48.7 | 73.3 |

The Haiku and Opus runs went 20 at a time, so read those times as rough.

## What this does not show

- The author of the skills also wrote the tasks. They are small, and the trap is visible in the request. Traps
  spread over several files were not tested.
- The agent was told to read the skill. Whether it picks up an installed skill by itself was not tested.
- The group without a skill was not fully clean. Personal instructions on the test machine reached both groups.
- Three checks were corrected after seeing answers. Under the original checks, the third model passed 8 of 10 with a skill
  instead of 10. The correction to the reset token check favours the skill. Without it, Haiku gains three tasks instead of
  four, which is still a trend.
- The exact version behind the name `opus` was not recorded.

## Run it yourself

The tasks and the checker are in [`eval/behaviour/`](../eval/behaviour/README.md). Every result, including the ones left
out here, is in the [full report](proposals/2026-12-08-behaviour-eval.md) (in Thai). If you run the tasks on another
model, open an [issue](https://github.com/fonewspyy/senior-engineer-skills/issues) with what you got.
