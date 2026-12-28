# Transfer to other documentation teams

The first page disclosure comparison found `rather than` more often on
disclosed pages. Two sections contributed most of the excess. This check
asks whether the direction persists across repositories. We chose the
projects below for English developer and product documentation after
inspecting repository names and popularity. We have not measured the
phrase in them for this study.

Use these 20 MicrosoftDocs repositories, all outside dotnet. Freeze their
default branch revisions at the last commit through December 27, 2026 UTC.

```text
azure-docs
PowerShell-Docs
WSL
Virtualization-Documentation
windowsserverdocs
win32
sql-docs
windows-dev-docs
sysinternals
terminal
edge-developer
azure-docs-powershell
SupportArticles-docs
minecraft-creator
semantic-kernel-docs
entra-docs
azure-docs-cli
m365copilot-docs
playfab-docs
vcpkg-docs
```

Per repository, take up to 3,000 Markdown paths ordered by the SHA-256
digest of `transfer1/` followed by the path. Exclude dot directories,
samples, snippets, includes, TOC, README, templates and non-English
locale directories. Discard files above 300,000 bytes. Keep the date,
label and word rules from the [disclosure comparison](DISCLOSURES.md).
Use one copy of each file digest per repository.

Compare explicitly assisted or generated pages to pages with no field,
using the same greedy match within a factor of 1.25 in word count.
Match within the first two path components of the containing directory
(or the entire directory for shallower pages). Keep all pairs in their
own repository. Check `rather than` only. Average the change in matching
sentences per 1,000 words within each repository and give each repository
one sign. Use a one-sided exact test on non-tied signs at 0.05. Keep
repositories with zero matches in the inventory. Report a secondary
breakdown limited to repositories with at least five pairs. Do not
substitute other repositories if any have no disclosures or fail to load.

This comparison tests transfer to other teams within one publisher.
A positive result can still reflect documentation conventions or a
different mix of tasks. It would provide no ground truth about which
phrases need an edit.
