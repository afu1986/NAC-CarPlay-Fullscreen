# CarPlay / Android Auto 滿版

[English](README.md) · [Français](README.fr.md) · 繁體中文

適用於 **NAC Wave 4 的 WHD 1920×720** 面板。
工具先辨識 NAC Wave 4，再依車機檔案雜湊選擇相容的投影配置。**CarPlay / Android Auto 滿版**包含有線 Android Auto 自動進入，已在 **`42.03.31.32`、`44.06.44.22` 與 `44.07.33.32`** 測試。只有 CarPlay 所需檔案相符時，採用 CarPlay 專用配置。
CarPlay 依原廠螢幕類型宣告實體尺寸。12.3 吋使用 `291×109 mm`，10.25 吋使用 `243×91 mm`。兩種螢幕的視訊皆維持 `1920×720`。

**v0.3.16** 優化 WHD 44.07.33.32 的 DLT 日誌輪替與前景許可寫入。實車暫掛通過三指選單、兩側觸控及倒車交接。

**v0.3.15** 補上 WHD `44.07.33.32` 開機側欄疊圖的實車前景格式。已在實車暫掛驗收倒車與退檔交接，冷開機、喚醒和左右邊緣觸控待驗收。重裝目前使用的投影版面即可更新。

本工具為獨立專案。安裝前請先確認車機、韌體與面板。

[相容性紀錄](docs/compatibility.md) · [安裝](#安裝) · [已知限制](#已知限制) · [還原](#還原)

> [!WARNING]
> **修改 NAC 前請先閱讀。**
>
> - **當地法規**。請先確認車輛使用地對車輛改裝及車載螢幕的規定，並查閱適用的保固與保險條款。
>   僅修改你有權變更的主機。
> - **故障與損壞風險**。工具會寫入系統儲存空間。斷電、寫入中斷或配置不相容，可能造成當機、
>   畫面或觸控失效、開機循環，甚至使 NAC 永久無法使用。
> - **不建議混用不同作者的功能。** 這些修改可能互相干涉，無法保證相容。
>   請在能自行判斷風險並處理問題的前提下，先[還原](#還原)先前的修改，再嘗試其他作者的功能。
> - **還原限制**。請停妥車輛、維持供電穩定，並保留經校驗的備份。
>   若主機無法開機或無法透過 SSH 連線，工具便無法還原，可能需要送修或更換主機。

## 台架實拍

| Apple CarPlay | Android Auto |
| --- | --- |
| ![WHD 台架螢幕顯示 Apple CarPlay 滿版](docs/images/carplay-fullscreen.jpg) | ![WHD 台架螢幕顯示 Android Auto 滿版](docs/images/android-auto-fullscreen.jpg) |

## CarPlay 畫面位移修正

CarPlay 預設置中。部分實體面板會裁掉滿版畫面的右緣，使右邊的內容或按鈕看不全。位移修正把 CarPlay 合成範圍縮至 `1912×720`，讓內容避開面板最右側 8 px。CarPlay 的視訊仍維持 `1920×720`。投影在前景時，修正也會讓觸控穿過透明側欄，回到原廠畫面時恢復側欄觸控。

適用於通過投影檔案校驗的 WHD `44.06.44.22`、`44.07.05.22` 和 `44.07.33.32`。`44.07.05.22` 兩種版面均已通過實機相容性檢查。

在 **Windows EXE** 的「檢查」或「安裝」選擇 **2. CarPlay 畫面位移修正**。在 **macOS 或 Linux** 的終端機執行下列指令，將 IP 換成 NAC 當下的 IPv4。檢查通過後再安裝。

```sh
python3 main.py --lang zh-TW --check --fix-carplay-offset 192.168.1.100
python3 main.py --lang zh-TW --install --fix-carplay-offset 192.168.1.100
```

`--right-margin` 仍可使用。要切回置中，執行一般的 `--install`，或依[還原](#還原)使用安裝前備份。

## 安裝

**Windows x64 EXE**。從 [GitHub Releases](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/releases) 下載 `NAC-Carplay-AndroidAuto-fullscreen.exe` 到可寫入的資料夾，直接雙擊。選擇語系後先做**檢查**。電腦需要 Windows OpenSSH 用戶端與既有的 SSH 存取，備份會儲存在 EXE 旁的資料夾。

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
  若有對應原廠檔，依 NAC 原路徑存放於指定目錄，再加上 `--stock-root DIRECTORY` 驗證舊版 CarPlay 配置的生成檔。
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

### 根檔案系統顯示 rw

SSH 存取設定可能讓根檔案系統在本次開機期間維持 `rw`。
安裝工具支援 NAND/UBIFS（`ubi0_51` 或 `/dev/ubi0_51`）與 eMMC/ext4（`/dev/mmcblk1p6`），根檔案系統可為 `ro` 或 `rw`。
安裝工具會保留根檔案系統原有的掛載模式。`/mnt/mmc_ovip` 一開始仍須為 `ro`。

如果 `--check` 仍回報掛載錯誤，請在 NAC 終端執行下列指令，回報時附上這兩行掛載資訊、韌體版本與連線方式。

```sh
awk '$2 == "/" || $2 == "/mnt/mmc_ovip"' /proc/mounts
```

## 已知限制

- 有線自動進入由手機插入 USB 的事件觸發，最多等待 15 秒，並核對檔位和前景狀態。平時無 USB 輪詢。若未自動進入，可用原廠 Android Auto 圖示手動開啟。
- CarPlay / Android Auto 滿版已在 `42.03.31.32` 台架及 `44.06.44.22`、`44.07.33.32` 實車測試。
- 工具會核對韌體系列、面板模式、檔案雜湊與掛載配置。
  檔案不相容或仍有暫存掛載覆蓋時會停止。
- CarPlay / Android Auto 滿版配置核對 40 項。`44.07.33.32` 的共用 `ScreenAreas.ini` 須符合原廠雜湊。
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

可透過 [GitHub Issues](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new/choose) 回報相容性、問題或提出功能建議。另見[貢獻指引](CONTRIBUTING.md)、[安全問題回報](SECURITY.md)、[更新紀錄](CHANGELOG.md)與[元件架構](docs/components.zh-TW.md)。

由 Justin Tsai（`afu1986`）維護。

## 相關專案

- [Omelnyk55/nac_unchained](https://github.com/Omelnyk55/nac_unchained)
- [MightyNoa/NAC-CarPlay-Fullscreen-44.06](https://github.com/MightyNoa/NAC-CarPlay-Fullscreen-44.06)
- [smeukinou/AugmentedNacWave4](https://github.com/smeukinou/AugmentedNacWave4)

## 前導專案與授權

[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac) 是準備 NAC SSH 存取的前導專案。NAC 滿版 CarPlay 以既有授權的 `root` SSH 存取為起點，負責套用修正及還原。

**授權** · [GPL-2.0-only](LICENSE)。第三方素材和原廠韌體依各自的權利條款。
