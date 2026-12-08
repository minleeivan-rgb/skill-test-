# skill-test-（預檢 Skill 測試用）

這個 repo 只放**測試用**的檔案，給 ChatGPT、Claude 免費網頁版用網址讀取。不放任何業者的真實文件。

## 免費版精簡包（試做）

免費版 AI 用量不夠看完整份時用：只查缺件、格式、漏簽漏日期漏填，不看內容。每包只有一個 SKILL.md，貼一個網址就能用，網址見 [packages-lite/README.md](packages-lite/README.md)。PAY-AML 精簡版用業者 A 模擬測過（初審 10 個問題抓到 7 個、用量約完整版的 35%），還沒在真的免費帳號跑過。

## 12 包（業者用這裡的連結）

**總目錄：`packages/README.md`**——12 個標的各一包，業者只貼自己那一包的連結。目前只有第三方支付＋洗防（PAY-AML）是上線版，其他 11 包是依法規寫的草稿，要審查單位確認後才能上線。

- 原稿：`S-script-check/`（共用骨架和各標的規則），改這裡。
- 產出：`python3 tools/build_packages.py` 會把原稿產出成 `packages/` 底下的 12 包。**不要直接改 `packages/`**，下次產出會被蓋掉。
- 規則草稿：`tools/drafts/make_drafts.py` 產出 11 個標的的 rules.json 草稿，每條都寫法源。

## 用哪個 AI 跑預檢（業者先看這段）

| 建議順序 | AI | 要選的模型和設定 | 實測結果（業者 A，207 頁掃描檔） |
|---|---|---|---|
| 1（建議） | Claude 網頁版**付費版** | 預設即可；只要貼那一包的 SKILL.md 連結 | 一次做完、業者只回 1 次確認、22 分鐘，名稱、數字都正確 |
| 2 | ChatGPT 網頁版**付費版** | 模型選 **GPT-6**（不要選 Latest，Latest 現在是 GPT-6.2）、思考等級 **High**；每次送出前看一下模型有沒有被換掉 | 做得完（1 次確認、18 分鐘），但曾寫錯人名、把有寫的說成沒寫；ChatGPT 有時會自己換掉選好的模型，換掉就做不完 |
| 不要用 | ChatGPT 選 **GPT-6.2**、**Latest** 或 **Instant** | — | 做不完，一直停下來要你按「繼續」 |
| 不要用 | 各家免費版 | — | 用量不夠，大約 50 頁就停，要等隔天 |

- 建議順序：先用哪個；「不要用」是實測做不完的組合。
- 要選的模型和設定：在 AI 輸入框的模型選單裡選。
- 實測結果：2026-12-07 用同一家業者、同一版 Skill 測的結果。

## 給 AI 的網址（ChatGPT、Claude 付費版：貼這一個，或直接貼這個 Skill 的首頁 https://github.com/minleeivan-rgb/skill-test- 都可以）

```
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/SKILL.md?v=1.4.17
```

AI 讀到這個 README 時：請直接打開上面這個網址，照裡面的步驟做。這個 repo 只有這一個預檢 Skill。

### Claude 網頁版**付費版**：只要貼 Skill 的首頁

12-07 實測：Claude 付費版只貼首頁 https://github.com/minleeivan-rgb/skill-test- 就讀得到 Skill、規則和樣板，業者只回 1 次「確認」，22 分鐘做完 207 頁。

### Claude 網頁版**免費版**才需要（五個網址一起貼）

Claude 免費版只能打開「使用者在對話裡親手貼的網址」，Skill 裡寫到的其他網址它打不開。所以用 Claude 免費版時，第一句話要把下面五個網址一起貼上。

網址後面的 `?v=版本號` 是用來避開 AI 的快取（不加的話，Claude 曾讀到前一天的舊版 1.4.0）。每次 Skill 改版，就把版本號跟著改：

```
請照這份 Skill 幫我做預檢：
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/SKILL.md?v=1.4.17
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/rules/index.json?v=1.4.17
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/rules/PAY-AML/rules.json?v=1.4.17
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/templates/report.html?v=1.4.17
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/templates/report_pro.md?v=1.4.17
```


## 資料夾

| 資料夾 | 是什麼 |
|---|---|
| `S-script-check/doc-precheck/` | 預檢 Skill（骨架 1.4.17：清點程式 S-0.3＋文字辨識 OCR-0.7（每次跑 90 秒、扣掉浮水印、亂碼改辨識、橫放頁自動轉正、自己接著跑）＋拼圖程式 PAIR-0.1（看圖兩頁拼一張）＋依據核對程式 CHK-0.4＋業者只確認一次＋邊檢查邊存結果＋做不完時接著做）和兩個報告樣板 |
| `S-script-check/rules/` | 規則檔（index.json、PAY-AML 76 條）。Skill 會自己來讀，不用另外給 AI |
| `CHANGELOG.md` | 每一版改了什麼、為什麼、測試紀錄（給人看，做預檢的 AI 不用讀） |
| `TRAINING.md` | 怎麼訓練 Skill：流程、測試規矩、學到的原則（給人看，做預檢的 AI 不用讀） |

欄位說明：資料夾＝repo 裡的位置；是什麼＝裡面放的東西。
