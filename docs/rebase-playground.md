<!-- docs/rebase-playground.md — exists purely to be committed against (the rebase side-quest) -->

# Rebase playground

This file has no job except to receive commits. If you're reading it during the rebase
side-quest: good, you're in the right place.

Things I believe about rebase (to be tested):

1. A branch is a pointer, not a container.
2. Rebase moves commits. (We'll see what "moves" actually means.)
3. A conflict is a question, not an error.
4. The commits after a rebase are copies — same patch, new identity.

Where am I? `git rev-parse --abbrev-ref HEAD` says: this branch. That's all HEAD is — a name
pointing at a name pointing at a commit.
