# NAC 滿版 CarPlay

[English](README.md) · [Français](README.fr.md) · 繁體中文

這是供 **PSA NAC Wave 4 車機**使用的獨立 SSH 工具，可將 **Apple CarPlay** 投影範圍從 1200×720 擴展至 **WHD 1920×720 全螢幕**，並調整側欄顯示及觸控切換。寫入前會檢查相容性並校驗備份。

Peugeot 寶獅、Citroën 雪鐵龍和 DS 車主請先確認車機和面板規格。僅憑 Peugeot 508 等車型名稱無法判定相容性。本專案由社群獨立維護。

[相容性與測試紀錄](docs/compatibility.md) · [安裝](#安裝) · [已知限制](#已知限制) · [還原](#還原)

| 設備與版本 | 狀態 |
| --- | --- |
| EUR NAC Wave 4 `44.07.33.32`、WHD 1920×720 | 滿版修正已在一台車實測。 |
| 其他 NAC `44.x.x.x`、WHD 1920×720 | 可執行檢查，須通過 SHA-256 及掛載核對。實車結果未驗證。 |
| NAC `42.x`、非 WHD 面板、RCC、IVI 或 Android Auto | 超出本工具的適用範圍。 |

> [!WARNING]
> **修改 NAC 前請先閱讀。**
>
> - **當地法規**。請先確認車輛使用地對車輛改裝及車載螢幕的規定，並查閱適用的保固與保險條款。
>   僅修改你有權變更的主機。
> - **故障與損壞風險**。工具會寫入系統儲存空間。斷電、寫入中斷或配置不相容，可能造成當機、
>   畫面或觸控失效、開機循環，甚至使 NAC 永久無法使用。
> - **還原限制**。請停妥車輛、維持供電穩定，並保留經校驗的備份。
>   若主機無法開機或無法透過 SSH 連線，工具便無法還原，可能需要送修或更換主機。

## 安裝

**Windows x64 EXE**。從 [GitHub Releases](https://github.com/afu1986/NAC-CarPlay-Fullscreen/releases) 下載 `NAC-CarPlay-Fullscreen.exe` 到可寫入的資料夾，直接雙擊。選擇語系後先做**檢查**。電腦需要 Windows OpenSSH 用戶端與既有的 SSH 存取，備份會儲存在 EXE 旁的資料夾。

Python 入口需要 macOS、Linux 或 Windows、Python 3.9 以上與 OpenSSH。
兩個入口都需要已授權的 NAC `root` SSH 存取。
首次連線時請核對 SSH 主機金鑰。

Windows 可在 PowerShell 使用 **OpenSSH 用戶端**，直接連到 NAC 的 SSH 連接埠 22。
SSH 驗證須能在不反覆提示下完成，例如將已授權的金鑰載入 Windows `ssh-agent`。
請先執行 `--check`。原生 Windows 的安裝與還原仍為測試版，待上車驗證。
若使用 Python 啟動器，將 `python3` 換成 `py -3`。

在專案根目錄執行，將 `192.168.1.100` 換成 NAC 當下的 IPv4。

```sh
python3 main.py --lang zh-TW --validate-payload
python3 main.py --lang zh-TW --check 192.168.1.100
python3 main.py --lang zh-TW --install 192.168.1.100
```

- `--validate-payload` 離線校驗差異規格與隨附工具。
  若有對應原廠檔，依 NAC 原路徑存放於指定目錄，再加上 `--stock-root DIRECTORY` 驗證生成檔。
- `--check` 檢查相容性與安裝狀態。`--install` 先校驗備份，再寫入、讀回校驗並重開。
  加上 `--no-reboot` 可自行重開。
- 在互動終端可省略 `--lang` 開啟選單，或指定 `en`、`fr`、`zh-TW`。
  省略 IPv4 時，工具會提示輸入。

在既有 NAC 終端執行 `ip -4 addr show scope global` 查 IPv4，輸入時省略網路前綴長度。
若有多個介面，可用 `ip route show default` 確認。
重開後用當下 IPv4 執行 `--check`，並在停妥時測試 CarPlay 觸控、原廠菜單及倒車。
需要更多診斷時加上 `--details`。

### 執行預覽

以下為實際 CLI 的模擬安裝輸出。

![繁體中文終端機執行預覽](docs/images/terminal-zh-TW.png)

## 常見問題

- **我的車可以用嗎？** 確認韌體系列和面板後執行 `--check --details`。通過代表程式核對項目符合，實車表現仍要依驗證紀錄判斷。
- **雜湊或掛載不符。** 先停止並回報配置。同一個韌體版號有可能對應不同檔案。
- **SSH 連不上。** 確認 NAC 當下的 IP 和既有授權 SSH 存取。Windows 可先確認 `ssh.exe`、`ssh-keyscan.exe` 都能執行。
- **服務或重開失敗。** 保留完整備份，查詢目前的 IP，先執行 `--check --details` 再決定是否重試。

## 已知限制

- 工具會核對韌體系列、面板模式、檔案雜湊與掛載配置。
  檔案不相容或仍有暫存掛載覆蓋時會停止。
- 共核對 12 項，可寫入 11 項。共用 `ScreenAreas.ini` 須符合原廠雜湊。
- 一台實車確認斷電後仍是滿版，倒車影像比例正常。從 CarPlay 叫出原廠菜單或直接切到倒車時，原廠側欄可能消失。
- 冷啟動後偶爾會殘留 DS 圖示。實體右緣可能略有裁切，即使截圖完整。貼邊觸控仍待完整驗收。

## 還原

請私下保留工具在 `nac-installer-backups/` 建立的完整備份子目錄。
使用建立備份的同版工具，並連線到同一台實體 NAC。

```sh
python3 main.py --lang zh-TW --restore "/你的備份路徑" 192.168.1.100
```

還原後重開 NAC，再以當下 IPv4 執行 `--check`。

## 專案與貢獻

可透過 [GitHub Issues](https://github.com/afu1986/NAC-CarPlay-Fullscreen/issues/new/choose) 回報相容性、問題或提出功能建議。另見[貢獻指引](CONTRIBUTING.md)、[安全問題回報](SECURITY.md)、[更新紀錄](CHANGELOG.md)與[元件架構](docs/components.zh-TW.md)。

由 Justin Tsai（`afu1986`）維護。

## 前導專案與授權

[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac) 是準備 NAC SSH 存取的前導專案。NAC 滿版 CarPlay 以既有授權的 `root` SSH 存取為起點，負責套用修正及還原。

**授權** · [GPL-2.0-only](LICENSE)。第三方素材和原廠韌體依各自的權利條款。
