// Keeps one comment per report on a pull request, for actions/github-script.
// Dependency-free: the jobs that call it hold a write token and install nothing.

// `marker` opens the comment's body and finds it again. A null `body` posts
// nothing, and resets an earlier comment to `empty`.
export async function keepComment(
  { github, context },
  { marker, body, empty },
) {
  const pr = context.payload.pull_request;
  // A newer push runs its own report; this one must not overwrite it.
  const latest = await github.rest.pulls.get({
    ...context.repo,
    pull_number: pr.number,
  });
  if (latest.data.head.sha !== pr.head.sha || latest.data.state !== "open") {
    return;
  }
  const comments = await github.paginate(github.rest.issues.listComments, {
    ...context.repo,
    issue_number: pr.number,
    per_page: 100,
  });
  const previous = comments.find(
    (comment) =>
      comment.user?.login === "github-actions[bot]" &&
      comment.body?.startsWith(marker),
  );
  const next = body ?? (previous ? empty : null);
  if (next === null || previous?.body === next) return;
  if (previous) {
    await github.rest.issues.updateComment({
      ...context.repo,
      comment_id: previous.id,
      body: next,
    });
  } else {
    await github.rest.issues.createComment({
      ...context.repo,
      issue_number: pr.number,
      body: next,
    });
  }
}
