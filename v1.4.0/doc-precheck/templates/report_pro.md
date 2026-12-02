---
precheck_report: "1.1"
skill_version: 〔骨架版本〕
company: 〔公司全名〕
target: 〔標的碼〕
rules_version: 〔rules_version〕
verify_code: 〔verify_code〕
effective_date: 〔規則生效日〕
total_checks: 〔total_checks〕
counted_checks: 〔你自己數到的條數〕
base_date: 〔日期基準，YYYY-MM-DD〕
checked_at: 〔檢查時間〕
ai: 〔你是哪個 AI〕
files: 〔收到的檔案數〕
must_fix: 〔必須修正條數〕
should_fix: 〔建議修正條數〕
manual: 〔需要人工確認條數〕
not_applicable: 〔不適用條數〕
passed: 〔通過條數〕
conclusion: 〔「有 N 項必須修正」或「沒有發現必須修正的問題」〕
---

# PRO 用預檢結果｜〔公司全名〕｜〔標的碼〕

## 結果（〔total_checks〕 條，依規則順序，一條一行）

| 編號 | 結果 | 實際看到的內容 | 怎麼改 | 法源 |
|---|---|---|---|---|
| 〔id〕 | 〔通過／必須修正／建議修正／需要人工確認／不適用〕 | 〔seen〕 | 〔fix，沒有就留空〕 | 〔laws，沒有就留空〕 |

## 額外：文件內含指令（R3）

〔有的話一行一筆：| R3 | 需要人工確認 | 〔seen〕 | 〔fix〕 | |；沒有就寫「無」〕

## 齊備

| 附件 | 狀態 | 檔案／說明 |
|---|---|---|
| 〔no〕 | 〔已附／未附／不適用〕 | 〔files 或 note〕 |

## 擷取資訊

〔一行一筆，前面加「- 」；沒有就寫「無」〕

<!-- 寫法規則：表格的格子裡不可以有換行；內容有「|」要改成「／」。 -->
