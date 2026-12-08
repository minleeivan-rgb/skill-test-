# 免費版精簡包 Lite

給免費版 AI 用：只查缺件、格式、漏簽漏日期漏填，不看內容。每包只有一個 SKILL.md（附件表和程式都在裡面），貼一個網址就能用。

| 標的 | 產業 | 法規 | 狀態 | 檔案大小 | 沒查的內容條數 | 網址 |
|---|---|---|---|---|---|---|
| ADS-PRV | 網路廣告平臺 | 個資 | 草稿 | 20 KB | 35 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/ADS-PRV/SKILL.md |
| ADS-CNS | 網路廣告平臺 | 消保 | 草稿 | 19 KB | 9 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/ADS-CNS/SKILL.md |
| ADS-AML | 網路廣告平臺 | 洗防 | 草稿 | 20 KB | 22 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/ADS-AML/SKILL.md |
| EC-PRV | 電商 | 個資 | 草稿 | 20 KB | 37 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/EC-PRV/SKILL.md |
| EC-CNS | 電商 | 消保 | 草稿 | 19 KB | 15 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/EC-CNS/SKILL.md |
| EC-AML | 電商 | 洗防 | 草稿 | 19 KB | 16 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/EC-AML/SKILL.md |
| PAY-PRV | 第三方支付 | 個資 | 草稿 | 20 KB | 35 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/PAY-PRV/SKILL.md |
| PAY-CNS | 第三方支付 | 消保 | 草稿 | 19 KB | 15 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/PAY-CNS/SKILL.md |
| PAY-AML | 第三方支付 | 洗防 | 上線 | 21 KB | 66 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/PAY-AML/SKILL.md |
| GAME-PRV | 網路連線遊戲 | 個資 | 草稿 | 20 KB | 35 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/GAME-PRV/SKILL.md |
| GAME-CNS | 網路連線遊戲 | 消保 | 草稿 | 19 KB | 24 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/GAME-CNS/SKILL.md |
| GAME-AML | 網路連線遊戲 | 洗防 | 草稿 | 20 KB | 16 | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/GAME-AML/SKILL.md |

產出程式：`tools/build_lite.py`（來源：packages/<標的>/rules.json、tools/lite/）。改了規則或程式，重跑一次 12 包一起更新。
