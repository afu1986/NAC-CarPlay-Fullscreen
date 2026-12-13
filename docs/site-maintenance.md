# Pages 維護及索引

網站來源在 `site/`。更新三語資料時同步核對 README 與[相容性紀錄](compatibility.md)。若工具版號變動，同步更新 `CHANGELOG.md` 和 `site/build.py` 的 SoftwareSourceCode 版號。網站使用相對資源路徑，可部署在專案子路徑。

## 本機預覽

```sh
python3 site/build.py /tmp/nac-pages
python3 site/validate.py /tmp/nac-pages
python3 -m http.server 8000 --bind 127.0.0.1 --directory /tmp/nac-pages
```

## 上線

1. 核准並合併文件與網站分支。
2. 於 Repository → Settings → Pages 選 **GitHub Actions**。
3. 從 Actions 手動執行 **Publish project website**，選擇 `main`。
4. 確認英文、法文與繁中頁面都回傳 HTTP 200，未知網址回傳 404。檢查 canonical、hreflang、sitemap、社群圖片與索引標頭。
5. 確認網址可公開存取後，再將 About 的 Website URL 設為專案網站。

[GitHub Pages 自訂部署](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

## Search Console

1. 建立 URL-prefix 資源 `https://afu1986.github.io/NAC-CarPlay-Fullscreen/`。
2. 選 HTML 標記驗證，把 `content` 的值放在 GitHub Actions repository variable `SEARCH_CONSOLE_TOKEN`，再部署一次。只有英文首頁會輸出驗證標記。
3. 驗證成功後，在 Sitemaps 提交 `sitemap.xml`。用 URL Inspection 分別檢查三個語系，再用 Page indexing 追蹤。
4. 在報告中區分已送出、已可索引及已收錄。Google 探索與收錄時間會變動。

專案網站在子路徑，爬蟲使用的是主機根目錄的 `/robots.txt`。本專案不建立子路徑 robots 檔。不送 Google Indexing API。FAQ 使用可直接讀取的 HTML。本網站使用 SoftwareSourceCode、WebSite 和 WebPage 資料，沒有虛構評價、售價和評論。

[Search Console 驗證](https://support.google.com/webmasters/answer/9008080) · [Google Sitemap 提交](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap) · [Google AI 搜尋指南](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
