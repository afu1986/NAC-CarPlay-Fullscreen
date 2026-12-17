"""Installer messages. OpenSSH and shell diagnostics retain their original language."""

LANGUAGES = ("en", "fr", "zh-TW")
MESSAGES = {language: {} for language in LANGUAGES}

# English | Français | 繁體中文
for row in """
CarPlay / Android Auto Fullscreen|CarPlay / Android Auto en plein écran|CarPlay / Android Auto 滿版
Detected a 1920×720 WHD panel.|Écran WHD 1920×720 détecté.|已辨識 1920×720 WHD 面板。
Verified read-only storage mounts.|Montages en lecture seule vérifiés.|已核對唯讀掛載。
System storage is already writable. The tool will leave its mount mode unchanged.|Le stockage système est déjà accessible en écriture. L’outil conservera son mode de montage.|系統分割區已可寫入。工具會保留目前的掛載模式。
Stopping CarPlay services.|Arrêt des services CarPlay.|正在停止 CarPlay 服務。
Temporarily opening system storage for writing.|Ouverture temporaire du stockage système en écriture.|正在暫時開放系統分割區寫入。
Temporarily opening interface storage for writing.|Ouverture temporaire du stockage de l’interface en écriture.|正在暫時開放介面分割區寫入。
Installing fullscreen CarPlay, sidebar and touch changes.|Installation du plein écran CarPlay et des adaptations des barres latérales et du tactile.|正在套用 CarPlay 滿版、側欄與觸控修正。
Restoring files from the backup.|Restauration des fichiers de la sauvegarde.|正在寫回備份檔案。
Touch switching is enabled at boot.|Bascule tactile activée au démarrage.|觸控切換已設為開機啟動。
Touch switching is disabled at boot.|Bascule tactile désactivée au démarrage.|觸控切換目前沒有隨車機開機啟動。
Verified the saved files.|Fichiers enregistrés vérifiés.|已核對寫入的檔案。
Interface storage is read-only again.|Le stockage de l’interface est de nouveau en lecture seule.|介面分割區已恢復唯讀。
System storage is read-only again.|Le stockage système est de nouveau en lecture seule.|系統分割區已恢復唯讀。
Reloading and starting CarPlay services.|Rechargement et démarrage des services CarPlay.|正在重新載入及啟動 CarPlay 服務。
The NAC already matches the requested state.|Le NAC est déjà dans l’état demandé.|車機已符合指定狀態。
Reverted the changes from this attempt.|Les changements de cette tentative ont été annulés.|已回復本次變更。
Automatic rollback failed. Keep the backup and stop retrying.|Le retour automatique a échoué. Conservez la sauvegarde et arrêtez les tentatives.|自動回復失敗。請保留備份並停止重試。
Unexpected file type on the NAC.|Type de fichier inattendu sur le NAC.|車機檔案類型與預期不符。
Unexpected service startup configuration.|Configuration de démarrage du service inattendue.|開機服務設定與預期不符。
The NAC panel mode is unsupported.|Mode d’écran du NAC non pris en charge.|車機面板模式未受支援。
Unexpected system mount source or access mode.|Source ou mode d’accès inattendu pour le montage système.|系統掛載來源或存取模式與預期不符。
Unexpected eMMC mount source or access mode.|Source ou mode d’accès inattendu pour le montage eMMC.|eMMC 掛載來源或存取模式與預期不符。
Unexpected NAC datastore location.|Emplacement des données du NAC inattendu.|車機資料目錄位置與預期不符。
A target is covered by a temporary mount.|Un montage temporaire masque un fichier cible.|有部署目標仍被暫存掛載覆蓋。
A NAC file differs from the supported states.|L’état d’un fichier du NAC est incompatible.|車機檔案與支援的狀態不符。
Another deployment holds the NAC lock.|Un autre déploiement détient le verrou du NAC.|另一輪部署已取得車機鎖定。
A target changed after the backup was taken.|Un fichier cible a changé après la sauvegarde.|備份後有部署目標發生變動。
{installed} matching targets, {pending} pending.|{installed} cibles conformes, {pending} à mettre à jour.|{installed} 項已符合目標，{pending} 項待更新。
Files were written. Reboot verification timed out. Check the current IPv4 and run --check.|Fichiers écrits. Le délai de vérification du redémarrage est écoulé. Vérifiez l’IPv4 actuelle et lancez --check.|檔案已寫入，但驗證重開逾時。請查詢當下 IPv4，再執行 --check。
Positional arguments|Arguments positionnels|位置參數
Options|Options|選項
Validated recipe structure and bundled helper hashes for {count} targets.|Structure de la recette et empreintes des auxiliaires vérifiées pour {count} cibles.|已核對 {count} 項部署目標的規格及隨附工具的 SHA-256。
The NAC returned an invalid check summary.|Le NAC a renvoyé un résumé de contrôle invalide.|車機回報的檢查摘要無效。
The NAC returned an unexpected number of targets.|Le nombre de cibles renvoyé par le NAC est inattendu.|車機回報的目標數量與預期不符。
The backup manifest does not match this installer.|Le manifeste de la sauvegarde ne correspond pas à cet installateur.|備份清單與這版安裝器不符。
The backup inventory does not match the targets.|L’inventaire de la sauvegarde ne correspond pas aux cibles.|備份項目與部署目標不符。
The backup inventory contains an unexpected target hash.|L’inventaire contient une empreinte de fichier inattendue.|備份清單含有不符預期的檔案雜湊。
The backup contains an invalid service state.|L’état du service dans la sauvegarde est invalide.|備份的服務狀態無效。
The backup contains an invalid service directory state.|L’état du répertoire du service dans la sauvegarde est invalide.|備份的服務目錄狀態無效。
Could not read this NAC’s network adapter identity.|Impossible de lire l’identité de l’interface réseau de ce NAC.|無法讀取這台 NAC 的網卡識別。
The NAC returned an invalid factory adapter identity.|Le NAC a renvoyé un identifiant d’interface réseau d’origine invalide.|車機原廠網卡識別無效。
The backup is missing the device identity records.|Les données d’identification de l’appareil manquent dans la sauvegarde.|備份缺少車機識別紀錄。
The backup contains an invalid device identity.|L’identité de l’appareil dans la sauvegarde est invalide.|備份的車機識別無效。
The SSH host key differs from the backup.|La clé d’hôte SSH diffère de celle de la sauvegarde.|SSH 主機金鑰與備份不符。
The network adapter identity differs from the backup.|L’identité de l’interface réseau diffère de celle de la sauvegarde.|網卡識別與備份不符。
Waiting for the NAC and its services ({seconds} s).|En attente du NAC et de ses services ({seconds} s).|正在等待車機及服務啟動（{seconds} 秒）。
Invalid arguments. Run with --help for usage.|Arguments invalides. Consultez --help.|參數無效。請執行 --help 查看用法。
Usage:|Utilisation :|用法
Fullscreen phone projection for NAC Wave 4 WHD.|Projection du téléphone en plein écran pour NAC Wave 4 WHD.|適用於 NAC Wave 4 WHD 的 CarPlay / Android Auto 滿版工具。
Show this help.|Afficher cette aide.|顯示使用說明。
Show the tool version.|Afficher la version de l’outil.|顯示工具版本。
Select the tool language.|Choisir la langue de l’outil.|選擇工具語言。
Current NAC IPv4 address.|Adresse IPv4 actuelle du NAC.|NAC 當下的 IPv4 位址。
Check compatibility and installation status.|Vérifier la compatibilité et l’état de l’installation.|檢查相容性與安裝狀態。
Back up and install the component.|Sauvegarder puis installer le composant.|備份後安裝元件。
Restore a backup from this NAC.|Restaurer une sauvegarde de ce NAC.|還原同一台 NAC 的備份。
Validate the offline recipe and helpers.|Vérifier la recette et les auxiliaires hors ligne.|離線校驗差異規格與隨附工具。
Also verify patched output against local stock files in this directory.|Vérifier aussi les fichiers générés à partir des originaux dans ce répertoire.|另用此目錄的原廠檔驗證套用差異後的結果。
Install and leave the reboot to the operator.|Installer et laisser l’opérateur redémarrer le NAC.|安裝後由操作者自行重開車機。
Show additional deployment diagnostics.|Afficher les diagnostics détaillés du déploiement.|顯示額外部署診斷。
Verified all generated payload hashes against local stock files.|Empreintes de tous les fichiers générés vérifiées à partir des originaux locaux.|已使用本機原廠檔驗證所有生成檔案的 SHA-256。
Connecting to {host}.|Connexion à {host}.|正在連線至 {host}。
Opening the initial Windows SSH session to identify the NAC.|Ouverture de la première session SSH sous Windows pour identifier le NAC.|正在建立第一條 Windows SSH 連線以辨識 NAC。
Verifying the NAC SSH host key for Windows reconnections.|Vérification de la clé d’hôte SSH du NAC pour les reconnexions sous Windows.|正在核對 Windows 後續連線使用的 NAC SSH 主機金鑰。
Testing the Windows SSH connection without prompts.|Test de la connexion SSH sous Windows sans invite.|正在測試 Windows SSH 非互動連線。
Windows SSH connection test passed.|Le test de connexion SSH sous Windows a réussi.|Windows SSH 非互動連線測試已通過。
The Windows SSH connection test timed out after {seconds} seconds.|Le test de connexion SSH sous Windows a expiré après {seconds} secondes.|Windows SSH 非互動連線測試等候 {seconds} 秒後逾時。
Verified SHA-256 for {count} deployment targets.|Empreintes SHA-256 vérifiées pour {count} cibles.|已驗證 {count} 項部署目標的 SHA-256。
Verified pre-install backup at {path}.|Sauvegarde avant installation vérifiée dans {path}.|已驗證安裝前備份，儲存於 {path}。
Rebooting the NAC.|Redémarrage du NAC.|正在重開 NAC。
SSH operation failed (exit status {status}).|Échec de l’opération SSH (code {status}).|SSH 操作失敗（狀態碼 {status}）。
Could not read or validate the required data.|Impossible de lire ou de valider les données requises.|無法讀取或驗證所需資料。
Install the Windows OpenSSH Client before connecting. Missing: {executable}.|Installez le client OpenSSH pour Windows avant la connexion. Fichier manquant : {executable}.|連線前請安裝 Windows OpenSSH 用戶端。缺少 {executable}。
This NAC SSH host key type is unsupported on Windows.|Ce type de clé d’hôte SSH du NAC n’est pas pris en charge sous Windows.|Windows 版未支援此 NAC 的 SSH 主機金鑰類型。
Could not verify the Windows SSH host key for subsequent connections.|Impossible de vérifier la clé d’hôte SSH pour les connexions suivantes sous Windows.|無法驗證 Windows 後續連線使用的 SSH 主機金鑰。
Windows needs SSH access without repeated password prompts. Load an authorized key into Windows ssh-agent, then try again.|Sous Windows, l’accès SSH doit fonctionner sans demandes répétées de mot de passe. Chargez une clé autorisée dans ssh-agent, puis réessayez.|Windows 版需要無須反覆輸入密碼的 SSH 存取。請將已授權的金鑰載入 Windows ssh-agent，再試一次。
The NAC factory network adapter identity is unavailable.|Impossible de lire l’identité de l’interface réseau d’origine du NAC.|目前無法讀取 NAC 原廠網卡識別。
The NAC network adapter identity changed between SSH connections.|L’identité de l’interface réseau du NAC a changé entre deux connexions SSH.|SSH 重新連線時，NAC 網卡識別已變更。
Android Auto requires matching stock services and screen-area configuration.|Android Auto exige la configuration d’origine de l’affichage et des services compatibles.|Android Auto 需要相符的原廠服務與顯示區設定。
A temporary Android Auto modification is still active.|Une modification temporaire d’Android Auto est toujours active.|車機仍在使用 Android Auto 暫測設定。
A temporary system information modification is still active.|Une modification temporaire des informations système est toujours active.|車機仍在使用暫測的系統資訊畫面。
The NAC is running a software update. Try again once it finishes.|Le NAC est en cours de mise à jour. Réessayez après la fin de l’opération.|車機正在更新軟體。請等更新完成再試。
The interface storage will be checked after reboot.|Le montage de l’interface sera vérifié après redémarrage.|介面分割區會在重開後核對。
The system storage will be checked after reboot.|Le montage système sera vérifié après redémarrage.|系統分割區會在重開後核對。
Projection files, Android Auto service and storage mounts verified after reboot.|Fichiers de projection, service Android Auto et montages vérifiés après redémarrage.|重開後已核對投影檔案、Android Auto 服務與儲存分割區掛載。
Operation cancelled.|Opération annulée.|已取消操作。
Exit|Quitter|離開
Select an operation [0–4, Enter = 1]: |Choisissez une opération [0–4, Entrée = 1] : |請選擇操作 [0–4，Enter = 1]：
Backup folder path [Enter to cancel]: |Chemin du dossier de sauvegarde [Entrée pour annuler] : |備份資料夾路徑 [按 Enter 取消]：
This operation writes to the NAC at {host}. Park the vehicle and keep power stable.|Cette opération écrit sur le NAC à l’adresse {host}. Garez le véhicule et maintenez une alimentation stable.|這項操作將寫入位址為 {host} 的 NAC。請停妥車輛並保持供電穩定。
Type 1 to confirm or press Enter to cancel: |Tapez 1 pour confirmer ou appuyez sur Entrée pour annuler : |輸入 1 確認，或按 Enter 取消：
Press Enter to close this window.|Appuyez sur Entrée pour fermer cette fenêtre.|按 Enter 關閉視窗。
Could not read the verified SSH host key.|Impossible de lire la clé d’hôte SSH vérifiée.|無法讀取已驗證的 SSH 主機金鑰。
The backup archive does not match its inventory.|L’archive de sauvegarde ne correspond pas à son inventaire.|備份封存與項目清單不符。
Reboot confirmed. Touch switching, CarPlay UI and DIPO are active.|Redémarrage confirmé. La bascule tactile, l’interface CarPlay et DIPO sont actives.|已確認重開，觸控切換、CarPlay 介面與 DIPO 均已啟動。
Enter a valid NAC IPv4 address.|Saisissez une adresse IPv4 valide pour le NAC.|請輸入有效的 NAC IPv4 位址。
Staging archive size: {size:,} bytes.|Taille de l’archive de transfert : {size:,} octets.|暫存封存大小為 {size:,} 位元組。
Touch switching is running.|La bascule tactile est en cours d’exécution.|觸控切換正在執行。
Touch switching is stopped.|La bascule tactile est arrêtée.|觸控切換目前未執行。
Backup restored. Reboot the NAC, then run --check.|Sauvegarde restaurée. Redémarrez le NAC, puis lancez --check.|已寫回備份。請重開 NAC，再執行 --check。
Fullscreen CarPlay is already installed.|CarPlay plein écran est déjà installé.|這台 NAC 已安裝滿版 CarPlay。
Files were written. Reboot the NAC to load the complete change.|Fichiers écrits. Redémarrez le NAC pour appliquer tous les changements.|檔案已寫入。重開 NAC 後會載入完整修正。
Kept remote recovery files at {path}.|Fichiers de récupération conservés sur le NAC dans {path}.|車機暫存還原檔已保留於 {path}。
The backup failed SHA-256 verification.|La vérification SHA-256 de la sauvegarde a échoué.|備份未通過 SHA-256 校驗。
The head unit did not identify itself as NAC Wave 4.|L’autoradio ne s’identifie pas comme un NAC Wave 4.|車機的系統識別未確認為 NAC Wave 4。
Correct CarPlay screen offset with an 8 px right margin and the sidebar touch fix.|Corriger le décalage de CarPlay avec une marge droite de 8 px et une correction du tactile des barres latérales.|修正 CarPlay 畫面位移，右側預留 8 px 並套用側欄觸控修正。
Centered CarPlay|CarPlay centré|CarPlay 置中
CarPlay screen offset correction (8 px right margin and sidebar touch fix)|Correction du décalage de CarPlay (marge droite de 8 px et correction du tactile des barres latérales)|CarPlay 畫面位移修正（右側預留 8 px，含側欄觸控修正）
Select CarPlay layout [1–2, Enter = 1]: |Choisissez la disposition CarPlay [1–2, Entrée = 1] : |選擇 CarPlay 版面［1–2，Enter 為 1］：
Detected {firmware}. Vehicle testing covers only {tested}. The verified file hashes still apply.|Version {firmware} détectée. Les essais sur véhicule portent uniquement sur {tested}. Les empreintes de fichiers vérifiées restent exigées.|已辨識 {firmware}。目前僅在 {tested} 通過實車測試，檔案仍須符合已驗證的 SHA-256。
The NAC returned an invalid staging path.|Le NAC a renvoyé un chemin temporaire invalide.|車機回報的暫存路徑無效。
The NAC operation failed (exit status {status}).|Échec de l’opération sur le NAC (code {status}).|車機操作失敗（狀態碼 {status}）。
Current NAC IPv4 address: |Adresse IPv4 actuelle du NAC : |NAC 當下的 IPv4 位址：
A file changed during restore preflight at {path}.|Le fichier {path} a changé pendant la vérification avant restauration.|還原預檢期間檔案已變更（{path}）。
The current file at {path} differs from both states recorded by this backup. Restore newer backups first if you installed another version.|Le fichier actuel {path} diffère des deux états enregistrés par cette sauvegarde. Si vous avez installé une autre version, restaurez les sauvegardes plus récentes en premier.|目前檔案（{path}）與這份備份的安裝前、安裝後狀態均不符。若曾安裝其他版本，請先還原較新的備份。
Unexpected firmware file at {path}.|Fichier du micrologiciel inattendu à l’emplacement {path}.|韌體檔案與預期不符（{path}）。
Patch output failed SHA-256 verification at {path}.|Le fichier généré a échoué à la vérification SHA-256 ({path}).|套用差異後未通過 SHA-256 校驗（{path}）。
Bundled helper failed SHA-256 verification at {path}.|L’auxiliaire fourni a échoué à la vérification SHA-256 ({path}).|隨附工具未通過 SHA-256 校驗（{path}）。
""".strip().splitlines():
    english, french, chinese = row.split("|")
    MESSAGES["fr"][english] = french
    MESSAGES["zh-TW"][english] = chinese
