# skill-test-（預檢 Skill 測試用）

這個 repo 只放**測試用**的檔案，給 ChatGPT、Claude 免費網頁版用網址讀取。不放任何業者的真實文件。

## 給 AI 的網址（ChatGPT 貼這一個，或直接貼這個 Skill 的首頁 https://github.com/minleeivan-rgb/skill-test- 都可以）

```
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/SKILL.md?v=1.4.10
```

AI 讀到這個 README 時：請直接打開上面這個網址，照裡面的步驟做。這個 repo 只有這一個預檢 Skill。

### 用 Claude 網頁版時（五個網址一起貼）

Claude 網頁版只能打開「使用者在對話裡親手貼的網址」，Skill 裡寫到的其他網址它打不開。所以用 Claude 時，第一句話要把下面五個網址一起貼上。

網址後面的 `?v=版本號` 是用來避開 AI 的快取（不加的話，Claude 曾讀到前一天的舊版 1.4.0）。每次 Skill 改版，就把版本號跟著改：

```
請照這份 Skill 幫我做預檢：
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/SKILL.md?v=1.4.10
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/rules/index.json?v=1.4.10
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/rules/PAY-AML/rules.json?v=1.4.10
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/templates/report.html?v=1.4.10
https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check/doc-precheck/templates/report_pro.md?v=1.4.10
```


## 資料夾

| 資料夾 | 是什麼 |
|---|---|
| `S-script-check/doc-precheck/` | 預檢 Skill（骨架 1.4.10：清點程式 S-0.2＋文字辨識 OCR-0.4（每次跑 90 秒、自己接著跑）＋業者只確認一次＋邊檢查邊存結果＋做不完時接著做）和兩個報告樣板 |
| `S-script-check/rules/` | 規則檔（index.json、PAY-AML 76 條）。Skill 會自己來讀，不用另外給 AI |
| `CHANGELOG.md` | 每一版改了什麼、為什麼、測試紀錄（給人看，做預檢的 AI 不用讀） |
| `TRAINING.md` | 怎麼訓練 Skill：流程、測試規矩、學到的原則（給人看，做預檢的 AI 不用讀） |

欄位說明：資料夾＝repo 裡的位置；是什麼＝裡面放的東西。
