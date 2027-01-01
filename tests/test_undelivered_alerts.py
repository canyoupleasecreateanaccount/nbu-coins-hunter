"""An alert nobody received must be sent again; one somebody received must not."""

import json

import pytest

import check_lots
import check_news
import check_sitemap
from telegram_notify import TelegramDeliveryError

ITEM = {"id": "2", "title": "Пам'ятна монета", "url": "u", "date": "", "price": "", "lastmod": ""}


@pytest.mark.parametrize("module,key", [(check_lots, "available_ids"), (check_news, "seen_ids"), (check_sitemap, "seen_ids")])
@pytest.mark.parametrize("delivered,expected", [(0, ["1"]), (1, ["1", "2"])])
def test_failed_alert_is_marked_seen_only_if_someone_got_it(monkeypatch, tmp_path, module, key, delivered, expected):
    path = tmp_path / "state.json"
    state = {key: ["1"], "baselined": True}
    monkeypatch.setattr(module, "SiteClient", lambda: None)
    monkeypatch.setattr(module, "load_state", lambda: state)
    monkeypatch.setattr(module, "save_state", lambda s: path.write_text(json.dumps(s)))
    if module is check_lots:
        monkeypatch.setattr(module, "fetch_products", lambda client: {"2": ITEM})
    elif module is check_news:
        monkeypatch.setattr(module, "fetch_articles", lambda client: {"2": ITEM})
    else:
        monkeypatch.setattr(module, "fetch_sitemap_articles", lambda client: {"2": ITEM})
        monkeypatch.setattr(module, "fetch_articles", lambda client, urls: {})
        monkeypatch.setattr(module, "fetch_article_title", lambda client, url: ITEM["title"])

    def fail(text):
        raise TelegramDeliveryError("boom", delivered=delivered)

    monkeypatch.setattr(module, "send_telegram", fail)

    with pytest.raises(TelegramDeliveryError):
        module.main()

    assert json.loads(path.read_text())[key] == expected
