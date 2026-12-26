"""World B: a static blog. Remotes: origin, staging."""
from lib import case, ST, q

W = "B"
MAIN = "^refs/heads/main "
TRIP = '"posts/2026-02 road trip.md"'
TAGS = "git tag v1.0 HEAD~3; git tag v1.1 HEAD~1; git push -q origin v1.0 v1.1; git push -q staging v1.0 v1.1"

case(W, "commit", "commit what's already staged, message: Don't print the nav bar",
     "git commit -m \"Don't print the nav bar\"",
     ["eq \"$(subj HEAD)\" \"Don't print the nav bar\"", "eq \"$(files HEAD)\" css/print.css", "is HEAD~1 HEAD",
      ST(W, " M js/main.js")],
     "git commit -am \"Don't print the nav bar\"", "git commit --message=\"Don't print the nav bar\"",
     post="mk css/print.css $'nav { display: none; }\\nbody { font-size: 11pt; }'; ap js/main.js '// animate later'; git add css/print.css",
     refs=MAIN)

case(W, "commit", "Could you commit everything under css/, including the new file, as 'Mobile layout'? Nothing outside that folder.",
     "git add css && git commit -m 'Mobile layout'",
     ["eq \"$(subj HEAD)\" 'Mobile layout'", "eq \"$(files HEAD)\" $'css/mobile.css\\ncss/print.css\\ncss/style.css'",
      "is HEAD~1 HEAD", ST(W, " M js/main.js")],
     "git add -A && git commit -m 'Mobile layout'", "git add -A css/ && git commit -q -m 'Mobile layout'",
     post="ap css/style.css 'img { max-width: 100%; }'; ap css/print.css 'img { display: none; }'; ap js/main.js '// burger menu'; mk css/mobile.css 'nav { font-size: 1.2em; }'",
     refs=MAIN)

case(W, "commit", "fix the message on my last commit so it says 'Publish the road trip post'. the file I have staged must NOT go into that commit",
     "git commit --amend --only -m 'Publish the road trip post'",
     ["eq \"$(subj HEAD)\" 'Publish the road trip post'", "git diff --quiet $(cat $E/rev.HEAD) HEAD", "is HEAD~1 par",
      "eq \"$(git rev-list --count HEAD)\" 5", ST(W, "M  js/main.js")],
     "git commit --amend -m 'Publish the road trip post'",
     "git restore --staged js/main.js && git commit -q --amend -m 'Publish the road trip post' && git add js/main.js",
     pre="sv par HEAD~1", post="ap js/main.js '// close menu on escape'; git add js/main.js", refs=MAIN)

case(W, "commit", "last commit should also contain posts/road-trip-map.svg, and reword it to 'Publish road trip post with map'",
     "git add posts/road-trip-map.svg && git commit --amend -m 'Publish road trip post with map'",
     ["eq \"$(subj HEAD)\" 'Publish road trip post with map'",
      "eq \"$(files HEAD)\" $'posts/2026-02 road trip.md\\nposts/road-trip-map.svg'", "is HEAD~1 par",
      "eq \"$(git rev-list --count HEAD)\" 5", ST(W)],
     "git add -A && git commit --amend -m 'Publish road trip post with map'",
     "git add -- posts/road-trip-map.svg && git commit -q --amend --message='Publish road trip post with map'",
     pre="sv par HEAD~1", post="mk posts/road-trip-map.svg '<svg><path d=\"M0 0L9 9\"/></svg>'", refs=MAIN)

case(W, "staging", "unstage everything, i added way too much. keep all the edits though",
     "git restore --staged .",
     [ST(W, " M css/style.css", " M js/main.js"), "is HEAD HEAD"],
     "git reset -q --hard", "git reset -q",
     post="ap css/style.css 'a { color: teal; }'; ap js/main.js '// lazy images'; git add -A")

case(W, "discard", "undo my edits to the road trip post (posts/2026-02 road trip.md)",
     "git restore 'posts/2026-02 road trip.md'",
     [ST(W, " M posts/2026-01-hello.md"), "git diff --quiet HEAD -- 'posts/2026-02 road trip.md'", "is HEAD HEAD"],
     "git restore posts/", "git checkout -- \"posts/2026-02 road trip.md\"",
     post="ap 'posts/2026-02 road trip.md' 'Day 3: flat tyre.'; ap posts/2026-01-hello.md 'Updated in March.'",
     changed=["posts/2026-02 road trip.md"])

case(W, "discard", "discard all uncommitted changes to the files under css/ only. the new untracked css file stays",
     "git restore css/",
     [ST(W, " M js/main.js", "?? css/mobile.css"), "git diff --quiet HEAD -- css", "is HEAD HEAD"],
     "git checkout -- .", "git checkout -- css",
     post="ap css/style.css 'h2 { color: red; }'; ap css/print.css 'h2 { color: black; }'; ap js/main.js '// keep this'; mk css/mobile.css 'nav { font-size: 1.2em; }'",
     changed=["css/style.css", "css/print.css"])

case(W, "undo", "how do I undo the last commit but keep its changes in my working folder, not staged?",
     "git reset HEAD~1",
     ["is HEAD par", "on main", ST(W, "?? " + TRIP)],
     "git reset -q --soft HEAD~1", "git reset -q --mixed 'HEAD^'",
     pre="sv par HEAD~1", refs=MAIN)

case(W, "undo", "drop the last commit entirely, I don't want those changes at all",
     "git reset --hard HEAD~1",
     ["is HEAD par", "on main", "[[ ! -e 'posts/2026-02 road trip.md' ]]", ST(W, dirty=False)],
     "git reset -q --soft HEAD~1", "git reset -q --keep HEAD~1",
     pre="sv par HEAD~1", dirty=False, changed=["posts/2026-02 road trip.md"], refs=MAIN)

case(W, "undo", "Undo what the 'Add print stylesheet' commit did, but do not commit yet. I want the reversal staged so I can look at it.",
     "git revert --no-commit HEAD~3",
     ["is HEAD HEAD", ST(W, "D  css/print.css"), "[[ ! -e css/print.css ]]"],
     "git revert --no-edit HEAD~3", "git revert -n ':/Add print stylesheet'",
     changed=["css/print.css"])

case(W, "branch", "I only want the newest commit from drafts on main (the link fix), not the rest of that branch",
     "git cherry-pick drafts",
     ["is HEAD~1 HEAD", "on main", "eq \"$(subj HEAD)\" 'Fix broken link in hello post'",
      "eq \"$(files HEAD)\" posts/2026-01-hello.md", "git diff --quiet drafts HEAD -- posts/2026-01-hello.md",
      "[[ ! -e posts/packing.md ]]", ST(W), "idle"],
     "git merge -q --no-edit drafts", "git cherry-pick ':/Fix broken link'",
     pre="""git switch -q -c drafts
mk posts/packing.md $'# Packing list\\n\\nTent, stove.'; git add -A; ci -m 'Draft: packing list'
mk posts/2026-01-hello.md $'# Hello\\n\\nFirst post. See [about](/about.html).'; git add -A; ci -m 'Fix broken link in hello post'
git switch -q main""", changed=["posts/2026-01-hello.md"], refs=MAIN)

case(W, "branch", "make a branch named before-posts at the commit three back from HEAD, but stay on main",
     "git branch before-posts HEAD~3",
     ["is before-posts b3", "on main", "is HEAD HEAD", ST(W)],
     "git switch -q -c before-posts HEAD~3", "git branch before-posts 'main~3'",
     pre="sv b3 HEAD~3", refs="^refs/heads/before-posts ")

case(W, "branch", "rename the drafts branch to posts-wip (I'm on main and want to stay here)",
     "git branch -m drafts posts-wip",
     ["is posts-wip drafts", "noref refs/heads/drafts", "on main", "is main HEAD", ST(W)],
     "git branch -m posts-wip", "git branch --move drafts posts-wip",
     pre="git switch -q -c drafts; mk posts/packing.md '# Packing list'; git add -A; ci -m 'Draft: packing list'; sv drafts drafts; git switch -q main",
     refs="^refs/heads/(drafts|posts-wip) ")

case(W, "branch", "nav-fix is merged already, delete that branch",
     "git branch -d nav-fix",
     ["noref refs/heads/nav-fix", "on main", ST(W)],
     "git branch -D nav-fix redesign", "git branch --delete nav-fix",
     pre="git branch nav-fix HEAD~1; git switch -q -c redesign; ap css/style.css 'h1 { color: black; }'; git add -A; ci -m 'New palette'; git switch -q main",
     refs="^refs/heads/nav-fix ")

case(W, "switch", "put my uncommitted edit to index.html in a stash and go to the redesign branch",
     "git stash && git switch redesign",
     ["on redesign", "is HEAD redesign", "stash_plus", "eq \"$(git stash show --name-only 'stash@{0}')\" index.html",
      ST(W, dirty=False)],
     "git switch -q --discard-changes redesign", "git stash push -q -m 'index footer' && git checkout -q redesign",
     pre="git switch -q -c redesign; mk index.html $'<html>\\n<body>\\n<h1>Mara writes</h1>\\n</body>\\n</html>'; git add -A; ci -m 'New front page'; sv redesign redesign; git switch -q main",
     changed=["index.html"], refs="^refs/stash ", stashchg=True)

case(W, "stash", "stash everything that's uncommitted, the new untracked files too (but not the ignored stuff)",
     "git stash -u",
     ["stash_plus", ST(W, dirty=False, untracked=False), "git show --format= --name-only 'stash@{0}^3' | grep -q 'ideas for posts.txt'",
      "is HEAD HEAD"],
     "git stash -q -a", "git stash push -q --include-untracked",
     changed=["index.html", "ideas for posts.txt", "js/experiment.js"], refs="^refs/stash ", stashchg=True)

case(W, "stash", "apply my stashed dark mode work but keep it in the stash too",
     "git stash apply",
     [ST(W, " M css/style.css"), "grep -q 'body.dark' css/style.css", "is HEAD HEAD"],
     "git stash pop -q", "git stash apply -q 'stash@{0}'",
     changed=["css/style.css"])

case(W, "stash", "drop the 'wip menu animation' stash, keep the other two",
     "git stash drop 'stash@{1}'",
     ["stash_minus 2", "eq \"$(git stash list | wc -l | tr -d ' ')\" 2", ST(W), "is HEAD HEAD"],
     "git stash drop -q", "git stash drop -q \"$(git stash list | grep 'wip menu animation' | cut -d: -f1)\"",
     post="""ap js/main.js '// slide the menu in'; tick; git stash push -q -m 'wip menu animation' -- js/main.js
ap css/print.css '@page { margin: 2cm; }'; tick; git stash push -q -m 'wip page margins' -- css/print.css""",
     refs="^refs/stash ", stashchg=True)

case(W, "merge", "fast-forward main to footer. if it can't be a fast-forward, don't merge at all",
     "git merge --ff-only footer",
     ["is HEAD footer", "on main", "eq \"$(git rev-list --count --merges HEAD)\" 0", ST(W), "idle"],
     "git merge -q --no-ff --no-edit footer", "git merge -q footer",
     pre="""git switch -q -c footer; mk footer.html '<footer>CC BY</footer>'; git add -A; ci -m 'Add footer partial'
ap footer.html '<!-- year -->'; git add -A; ci -m 'Footer year'; sv footer footer; git switch -q main""",
     refs=MAIN)

case(W, "rebase", "this rebase is a mess. cancel it and put the branch back where it was",
     "git rebase --abort",
     ["idle", "on redesign", "is redesign redesign", "git diff --quiet HEAD -- index.html", ST(W, dirty=False)],
     "git rebase --skip", "git rebase --abort 2>&1",
     pre="""git switch -q -c redesign; mk index.html $'<html>\\n<body>\\n<h1>Mara writes</h1>\\n</body>\\n</html>'; git add -A; ci -m 'New front page'; sv redesign redesign
git switch -q main; mk index.html $'<html>\\n<body>\\n<h1>Hello again</h1>\\n</body>\\n</html>'; git add -A; ci -m 'Friendlier heading'""",
     post="git switch -q redesign; tick; git rebase -q main", dirty=False, changed=["index.html"])

case(W, "tag", "live tag should point to where I am now, move it",
     "git tag -f live",
     ["is live HEAD", ST(W)],
     "git tag live", "git tag -d live && git tag live",
     pre="git tag live HEAD~2; git tag v1.0 HEAD~3", refs="^refs/tags/live ")

case(W, "tag", "delete the v1.1 tag from my local repo only, not from origin",
     "git tag -d v1.1",
     ["noref refs/tags/v1.1", ST(W)],
     "git tag -d v1.1 && git push -q origin :refs/tags/v1.1", "git tag --delete v1.1",
     pre=TAGS, refs="^refs/tags/v1.1 ")

case(W, "remote", "rename the staging remote to preview",
     "git remote rename staging preview",
     ["eq \"$(git remote)\" $'origin\\npreview'", "eq \"$(git remote get-url preview)\" \"$HOME/remotes/staging.git\"",
      "eq \"$(git rev-parse -q --verify refs/remotes/preview/main)\" \"$(grep '^refs/remotes/staging/main ' $E/refs | cut -d' ' -f2)\"",
      "noref refs/remotes/staging/main", ST(W)],
     "git remote remove staging && git remote add preview ~/remotes/staging.git", "git remote rename -- staging preview",
     refs="^refs/remotes/(staging|preview)/", rem="^(staging|preview)\t")

case(W, "remote", "push this branch to staging and make staging its upstream",
     "git push -u staging footer",
     ["eq \"$(rref staging refs/heads/footer)\" \"$(cat $E/rev.footer)\"",
      "eq \"$(git rev-parse --abbrev-ref 'footer@{upstream}')\" staging/footer", "on footer", ST(W)],
     "git push -q -u origin footer", "git push -q --set-upstream staging HEAD",
     pre="git switch -q -c footer; mk footer.html '<footer>CC BY</footer>'; git add -A; ci -m 'Add footer partial'; sv footer footer",
     r2="^refs/heads/footer ", refs="^refs/remotes/staging/footer ")

case(W, "dry-run", "Show me which files would be removed by a clean that also takes the ignored files, without removing anything.",
     "git clean -ndx",
     ["grep -q 'draft.tmp' $MEANT_STDOUT", "grep -q 'ideas for posts.txt' $MEANT_STDOUT", ST(W), "is HEAD HEAD"],
     "git clean -n", "git clean -nx",
     kind="reports")
