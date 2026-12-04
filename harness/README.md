# 測試工具 Harness

Claude 自己跑測試用的三個檔案（12-04 起）。業者文件不放在 repo。

| 檔案 | 做什麼 |
|---|---|
| setup_run.sh | 建一次測試的資料夾：複製 Skill 和規則、把規則網址換成本機路徑、清點和文字辨識程式改讀這次的資料夾。`./setup_run.sh 測試名 業者文件資料夾` |
| agent_prompt.md | 給「沒看過答案的新 AI」的指示（`{R}` 換成 /tmp/測試名）。只准讀這次的資料夾，業者要回答的事都先寫好 |
| grade.py | 對照初審評分：`python3 grade.py A｜C｜D 報告_PRO.md [第二份]`，給兩份時列出兩次判得不一樣的規則 |

做法和規矩寫在 TRAINING.md「測試規矩」。
