# Terminal install

For installing Tutorbench in Claude Code from the terminal instead of uploading a zip.

[← Back to the README](../README.md)

## Claude Code

A plugin or upload from Claude chat only syncs to Claude Code when you sign in with a Claude account, not with an API key or a cloud provider login. Use one of these routes instead.

**Stay up to date with the repo** (Mac or Linux, needs git). Clone once and link the skill folder:

```bash
git clone https://github.com/nishkarsh-shah/tutorbench.git ~/tutorbench
mkdir -p ~/.claude/skills && ln -sfn ~/tutorbench/tutor ~/.claude/skills/tutor
```

Update any time with:

```bash
git -C ~/tutorbench pull
```

**Install by hand** (no upload, no git). On Mac or Linux this downloads the zip and unpacks it. Run the same command again to update.

```bash
mkdir -p ~/.claude/skills && curl -fsSL -o /tmp/tutor.zip https://github.com/nishkarsh-shah/tutorbench/releases/latest/download/tutor.zip && unzip -o /tmp/tutor.zip -d ~/.claude/skills
```

On Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Invoke-WebRequest https://github.com/nishkarsh-shah/tutorbench/releases/latest/download/tutor.zip -OutFile "$env:TEMP\tutor.zip"
Expand-Archive "$env:TEMP\tutor.zip" -DestinationPath "$HOME\.claude\skills" -Force
```

**Note:** pick one route. If you also sync from Claude chat and install locally, Tutorbench can show up twice. To switch routes, remove the old copy first: `rm -rf ~/.claude/skills/tutor`
