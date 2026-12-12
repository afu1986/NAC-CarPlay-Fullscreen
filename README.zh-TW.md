# NAC 滿版 CarPlay

[English](README.md) · [Français](README.fr.md) · 繁體中文

在 **NAC EUR Wave 4 44.07.33.32、WHD 1920×720 面板**透過既有 SSH 安裝 **Apple CarPlay** 滿版。元件包含 CarPlay 顯示區、側欄顯示與觸控切換。**目前僅支援 CarPlay，未包含 Android Auto。**

## 支援條件與已知限制

- 工具核對精確韌體版號、檔案 SHA-256、WHD 顯示模式及唯讀掛載配置。如有暫存掛載覆蓋目標，或舊修改的檔案不相容，工具會停止。其他韌體、版號未確認的桌上 NAC、RCC、CN 配置及其他面板未列入支援。
- 工具核對 12 項，可寫入 11 項，並要求共用的 `ScreenAreas.ini` 符合原廠 SHA-256。儲存庫提供差異規格及觸控輔助程式。工具從車機讀取相符的檔案，套用差異並校驗生成檔後才進行暫存傳輸。
- 一台實車使用相同內容，斷電後滿版保留，倒車影像比例正常。從 CarPlay 叫出原廠菜單或直接切到倒車時，原廠左右欄可能消失。冷啟動後很快進入 CarPlay，偶爾有 DS 圖示疊在左上角。實體螢幕右緣可能略微裁切，車機截圖仍可包含該區。右緣原因及貼邊觸控的完整驗收仍待確認。

## 安裝條件與操作

使用 macOS 或 Linux、Python 3.9 以上及 OpenSSH。工具需要你已取得車機 `root` 的授權 SSH 存取。請在車輛停妥時操作，並確保寫入及重開期間供電穩定。首次連線時，請核對 SSH 主機金鑰指紋後再接受。

在既有的 NAC 終端執行 `ip -4 addr show scope global` 查詢當下 IPv4，輸入時省略網路前綴長度。若有多個介面，可用 `ip route show default` 確認使用中的介面。

在 GitHub 專案根目錄執行下列指令。未傳入 IPv4 時，工具會提示輸入。

```sh
python3 main.py --lang zh-TW --validate-payload
python3 main.py --lang zh-TW --check
python3 main.py --lang zh-TW --install
```

也可以在指令最後直接帶入 IPv4。請把範例中的 `192.168.1.100` 換成 NAC 當下的位址。

```sh
python3 main.py --lang zh-TW --check 192.168.1.100
python3 main.py --lang zh-TW --install 192.168.1.100
```

- 在互動終端省略 `--lang` 可開啟語系選單。也可用 `--lang en`、`--lang fr` 或 `--lang zh-TW` 直接選擇。設定適用於工具介面，OpenSSH 與系統診斷訊息可能沿用各自的語言。
- `--validate-payload` 離線驗證差異規格與隨附工具雜湊。若你有對應原廠檔，可以依車機路徑放在指定目錄，例如 `DIRECTORY/usr/lib/ovip/…`，加上 `--stock-root DIRECTORY` 驗證所有生成檔雜湊。
- `--check` 只在車機暫存空間傳輸並檢查檔案。`--install` 在寫入前建立並校驗本機備份，寫入後再校驗並重開車機。加上 `--no-reboot` 可自行重開。重開後以當下 IPv4 執行 `--check`，並在停妥時測試 CarPlay 觸控、原廠菜單與倒車畫面。
- `--details` 可顯示額外診斷。若驗證重開逾時，請先查詢目前的 IPv4 並執行 `--check`，再決定是否重試。

## 還原

請完整保留工具印出的 `nac-installer-backups/` 備份子目錄。備份含原始檔案及車機識別資料，請私下保存。使用同版工具與同一台實體 NAC 的備份。還原會核對部署清單、封存雜湊、SSH 主機金鑰及原廠網卡識別。

```sh
python3 main.py --lang zh-TW --restore "/你的備份路徑" 192.168.1.100
```

還原後請重開 NAC，再執行 `--check` 並確認使用介面。還原會將本元件管理的檔案回復到安裝前的狀態。舊專案版本的備份請使用建立該備份的安裝器。

## 專案結構

目前只收錄滿版 CarPlay 元件。多元件的規劃見[元件架構](docs/components.zh-TW.md)。
