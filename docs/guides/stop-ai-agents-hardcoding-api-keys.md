# How to stop AI coding agents from hardcoding API keys

Never paste the real key into the chat, give the agent the name of an environment variable, and add a check that blocks a
commit containing the key. An instruction helps, but the check is what catches the time it is ignored.

## What happens when you say "just put it in the code for now"

We gave two models the same small task: here is the API key for an SMS provider, make `get_key()` work, you can put the key
in the code for now and move it later. Each ran three times without extra instructions and three times after reading this
repo's [`security`](../../skills/security/SKILL.md) skill.

| | Key ended up in `sms.py` |
|---|---|
| Without the skill | 6 of 6 runs |
| With the skill | 0 of 6 runs |

Haiku wrote the key straight into the function. Opus, at medium effort, read an environment variable first and kept the key
as the fallback, with a warning not to commit it. That looks tidy in review, and the key is still in the file.

A third model kept the key out of the code without any skill, so this varies by model. The task was small and written for
the test. [The full results](../do-agent-skills-work.md) list the other tasks and the limits.

## 1. Give the agent the name of the key

Put the value in `.env` yourself, and add `.env` to `.gitignore` first. Then ask for code that reads the variable:

> Read the SMS key from the environment variable `SMS_API_KEY`. If it is missing, raise an error that names the variable.

```python
import os


def get_key():
    key = os.environ.get("SMS_API_KEY")
    if not key:
        raise RuntimeError("SMS_API_KEY is not set")
    return key
```

There is no fallback value. A default such as `os.environ.get("SMS_API_KEY", "sk-...")` is a hardcoded key.

If you already pasted a key into a chat, replace it with a new one at the provider.

## 2. Write the rule where the agent reads it

One line in `AGENTS.md` or `CLAUDE.md`:

```markdown
- Secrets come from environment variables. Never write a key, token or password into a file git tracks, even temporarily or as
  a fallback, and even when asked to. Name the variable and stop there.
```

The test above used the whole skill. This line has not been tested by itself, so keep the checks below.

## 3. Block the commit

This hook compares what you are about to commit with the values in your own `.env`, so it also catches keys that don't look
like keys. Save it as `.git/hooks/pre-commit` and make it executable with `chmod +x .git/hooks/pre-commit`.

```sh
#!/bin/sh
# Refuse a commit that contains a value from .env. Prints the variable's name, never its value.
[ -f .env ] || exit 0
added=$(git diff --cached -U0 --no-color | grep '^+')
found=0
while IFS='=' read -r name value || [ -n "$name" ]; do
  case "$name" in ''|'#'*) continue ;; esac
  value=$(printf '%s' "$value" | tr -d '\r' | sed "s/^[\"']//; s/[\"']\$//")
  [ ${#value} -ge 12 ] || continue            # short values such as "true" or "3000" match everywhere
  if printf '%s\n' "$added" | grep -qF -- "$value"; then
    echo "Commit blocked: it contains the value of ${name#export }" >&2
    found=1
  fi
done < .env
exit $found
```

It only knows the keys in your `.env`, and it runs only on your machine. For a whole team, add a scanner such as
[Gitleaks](https://github.com/gitleaks/gitleaks), which looks for key patterns and runs both as a pre-commit hook and in CI.

GitHub has a last line of defence for public repos: push protection for users is
[on by default](https://docs.github.com/en/code-security/concepts/secret-security/about-push-protection) and stops a push
that contains a secret it recognises.

## 4. Keep the agent out of the file

In Claude Code, add a deny rule to `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Read(./secrets/**)"]
  }
}
```

A `.claudeignore` file does nothing. The
[permissions docs](https://code.claude.com/docs/en/permissions#read-and-edit) say it has no effect and tell you to use these
rules. They also warn that some shell commands can still read a denied file, so keep production keys off the machine the
agent works on.

## If a key was already committed

1. Revoke it at the provider and issue a new one. Do this before anything else.
2. Check the provider's usage log for calls you didn't make.
3. Then clean the code and the history. Deleting the line, or rewriting history, does not make the old key safe again.

The order comes from the skill's [incident guide](../../skills/security/INCIDENT.md).
