// Starts the "Check NBU coin news" workflow on a reliable clock.
//
// GitHub's own cron delivers only a few of the runs it is asked for, hours
// late, while a workflow_dispatch run starts immediately. The schedule is
// in wrangler.toml; the GitHub cron stays on as a backup.

async function notify(env, text) {
  // Optional: without these two secrets, failures are only in the Worker's logs.
  if (!env.TELEGRAM_BOT_TOKEN || !env.TELEGRAM_CHAT_ID) return;
  const resp = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendMessage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chat_id: env.TELEGRAM_CHAT_ID, text }),
  });
  if (!resp.ok) console.error(`Telegram returned HTTP ${resp.status}`);
}

async function dispatch(env) {
  const url = `https://api.github.com/repos/${env.GITHUB_REPO}/actions/workflows/${env.WORKFLOW_FILE}/dispatches`;
  const resp = await fetch(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GITHUB_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "nbu-coins-hunter-trigger", // GitHub rejects requests without one
    },
    body: JSON.stringify({ ref: "main" }),
  });
  if (!resp.ok) throw new Error(`GitHub returned HTTP ${resp.status}`);
}

export default {
  // No fetch handler on purpose: nobody can start runs through a public URL.
  async scheduled(event, env) {
    try {
      await dispatch(env);
    } catch (error) {
      // 401 here usually means the GitHub token has expired.
      await notify(env, `⚠️ Cloudflare не зміг запустити перевірку монет: ${error.message}`);
      throw error; // marks this cron run as failed in the Cloudflare dashboard
    }
  },
};
