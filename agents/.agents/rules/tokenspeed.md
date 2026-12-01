# TokenSpeed

Applies when: Working in a TokenSpeed checkout, identified by its project instructions and its python/tokenspeed and tokenspeed-kernel source trees, including a renamed checkout or Git worktree, or pushing a branch or opening a pull request for lightseekorg/tokenspeed.

## Pull request branches

- Push every branch that will become a pull request to lightseekorg/tokenspeed itself (the `origin` remote of `/root/tokenspeed`), never to a fork, and open the pull request from that branch. The repository's `PR Source Policy` workflow closes a fork pull request from anyone with write access as soon as it opens; the project's `AGENTS.md` (Public pull requests) states the rule and why: only same-repository branches get repository secrets, the automated code review and the full CI.
- Choose the remote before the first push of a pull-request branch, and set the local branch's upstream to `origin/<branch>`. A fork remote is for scratch branches only.
- Pushing that branch is a publishing push under the shared Git policy: name the remote, branch and commits, and push only on an explicit request.
- Create and edit pull requests as the `jerryyin` GitHub account for that one command, without switching the active account: `GH_TOKEN=$(gh auth token --user jerryyin) gh pr create --repo lightseekorg/tokenspeed ...`. The active `gh` account on these hosts is enterprise-managed and is refused on `createPullRequest`.
