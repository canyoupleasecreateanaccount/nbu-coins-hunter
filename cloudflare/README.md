# Запуск перевірки через Cloudflare Worker

Власний cron GitHub спрацьовує рідко й із запізненням на години. Цей Worker
кожні 30 хвилин сам запускає `check-coin-news.yml` через `workflow_dispatch`.

1. Створіть у GitHub fine-grained token: доступ лише до цього репозиторію,
   дозвіл **Actions: Read and write**.
2. З теки `cloudflare/`:

   ```bash
   npx wrangler login
   npx wrangler deploy
   npx wrangler secret put GITHUB_TOKEN
   npx wrangler secret put TELEGRAM_BOT_TOKEN   # необов'язково
   npx wrangler secret put TELEGRAM_CHAT_ID     # необов'язково
   ```

3. Дочекайтесь :07 або :37 і перевірте, що на вкладці Actions з'явився запуск
   із подією `workflow_dispatch`.
4. У GitHub додайте змінну репозиторію (Settings → Secrets and variables →
   Actions → Variables) `MIN_RUNS_PER_DAY` = `8`. Тоді watchdog повідомить,
   якщо Worker перестане працювати: сам GitHub cron стільки запусків не дає.

Для форку змініть `GITHUB_REPO` у `wrangler.toml`. Частота задається там само.
