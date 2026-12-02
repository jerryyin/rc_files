# TokenSpeed

Applies when: Working in a TokenSpeed checkout, identified by its project instructions and its python/tokenspeed and tokenspeed-kernel source trees, including a renamed checkout or Git worktree, or pushing a branch or opening a pull request for lightseekorg/tokenspeed.

## Pull request branches

- Push every branch that will become a pull request to lightseekorg/tokenspeed itself (the `origin` remote of `/root/tokenspeed`), never to a fork, and open the pull request from that branch. The repository's `PR Source Policy` workflow closes a fork pull request from anyone with write access as soon as it opens; the project's `AGENTS.md` (Public pull requests) states the rule and why: only same-repository branches get repository secrets, the automated code review and the full CI.
- Choose the remote before the first push of a pull-request branch, and set the local branch's upstream to `origin/<branch>`. A fork remote is for scratch branches only.
- Pushing that branch is a publishing push under the shared Git policy: name the remote, branch and commits, and push only on an explicit request.
- Create and edit pull requests as the `jerryyin` GitHub account for that one command, without switching the active account: `GH_TOKEN=$(gh auth token --user jerryyin) gh pr create --repo lightseekorg/tokenspeed ...`. The active `gh` account on these hosts is enterprise-managed and is refused on `createPullRequest`.

## Review bots

Every pull request gets two automated reviews. Check a change against both before pushing it, as part of the self-review.

- **Claude PR review** follows the checkout's `REVIEW.md` after its `AGENTS.md`: severity-prefixed findings, its "Focus on" list, and the design document for each changed area. Read the rows of its domain table that match the diff.
- **lightseek-bot style review** checks changed lines (vendored and generated code skipped) against pinned copies of the Google Python Style Guide for Python, Google's C++ guide with the C++ Core Guidelines for C++ and CUDA, and Google's then Microsoft's writing guides for documentation. `AGENTS.md` and the formatter configuration take precedence. Where the `style-review` skill is installed, it is that bot's exact instruction set: run it on the diff.
- The style finding to expect on any new API: a public function, class or dataclass without a typed signature, or without a docstring that explains it (`AGENTS.md`: "When defining new public APIs, explain arguments and returns in the docstring"). Type every parameter and return of a function other modules call, importing types under `TYPE_CHECKING` where a runtime import would cycle; give the docstring `Args:` and `Returns:` sections, and every new public class or `NamedTuple` an `Attributes:` section that states each field's meaning and units.
