# 報告與預測狀態

學號 VX6152014；本輪日期 2026-12-15（Asia/Taipei）。助理協助撰寫，請本人核對並理解。

| 任務 | 目前完成 | 尚未完成 |
|---|---|---|
| T1 | 三題預測與靜態推導、自訂 RAM 修正方案 | 預測 push、UART21/42、512KiB fault與修正、400/1100 loops量測 |
| T2 | **三題指定參數量測、計算、逐指令與逐週期證據** | 本人核對、正式繳交 |
| T3 | 三題預測、report-irq與兩個counter實驗程式 | 預測 push、timer52與cosim、三次中斷、逐事件配平、counter量測 |
| T4 | 三題預測、自訂hazard及serialization程式 | 預測 push、baseline data-access數值補充預測、wait3/2、三種管線波形與CPI |
| T5 | 三題預測、device/RAM程式、既有baseline事後比較 | 預測 push、RAM_WAIT3、device波形、新run比較；Q1第一次量測前無預測的限制 |

- 原始預測：[notes](../notes/)，已本機提交為 `ece3241cef899988e2aa52c3fbf38b1f1011392c`。
- 已完成報告：[T2](t2.md)。原始logs與FST在 [build/reports/20261215](../build/reports/20261215/)。
- 待量測報告：[T1](t1.md)、[T3](t3.md)、[T4](t4.md)、[T5](t5.md)。這些明確標示未完成，不能直接當完整作業繳交。
- 後續命令與必須插入的預測提交階段：[measurement-plan.json](measurement-plan.json)。它是計畫，不是已執行紀錄。
- 證據雜湊：[artifact-manifest.json](evidence/artifact-manifest.json)；原始預測雜湊：[prediction-sha256.json](evidence/prediction-sha256.json)。

## 推送前的具體範圍

目標是本人既有 fork `https://github.com/ggyy0822/ca2026-mycpu.git` 的 `main`，不是 upstream。
`ece3241`只新增15份預測、7個report實驗程式及MANIFEST的7行；
後續報告提交包含reports文字、少量CSV/JSON/動態指令摘錄及實驗程式的穩定輸出修正。
先前Scala、quiz組合語言、QR修正、AGENTS.md刪除等工作樹變更**沒有被包含進本次預測提交**。
不推送數百MB的build輸出、不強制推送、不關閉hook、不代答人身review。

推送命令被自動核准審查拒絕，未執行；理由是未明確授權具體遠端、分支和內容範圍。
需要使用者明確授權這個推送，之後才能繼續有「先push」要求的指定參數實驗。
目前五個read-only prediction gate都如實拒絕，理由為prediction commit尚未push。

## 需要本人處理

1. 明確授權上述fork/main的預測與報告推送；推送成功前不要自行先跑指定參數。
2. 閱讀並能推導各份預測；目前部分cycle/CPI是粗估，未寫成已確認的精確結果。
   T4 Q1還需從baseline的retire log數出Ndata，再先提交數值補充預測才做wait-state實驗。
3. 先前T5 Q1的指定benchmark已在2026-12-14 baseline跑過，不能靠新commit回補第一次事前預測。
   向老師說明實際時間順序、確認是否接受新的實驗或需另作補充；不可改寫時間戳或歷史冒充。
4. 正式提交既有Scala/quiz修改時，在自己的終端機執行 `make review`，用自己的話回答題目。
   [課程規定](../README.md#the-review-of-a-push)要求本人作答；本輪沒有代答、偽造review note。
5. 核對Git作者身分：本機目前自動使用「林竣堂 <ggyy_0822@MacBook-Air-3.local>」。
   如需改成GitHub/學校email，在後續提交前設定repo的user.name/user.email；不要在量測後任意改寫預測commit。
6. 在fork的Actions啟用workflow，確認history與review檢查；依課程handout指定位置繳交報告。
   這個repo README沒有提供handout的實際繳交入口，尚未代為繳交。
7. 親自準備現場答辯：離線、無筆記/助理，解釋修改、預測指定變更並現場測試。

## 重現與檢查

T2命令、時間、exit code保存在 `build/reports/20261215/t2-results.json`，
分析及FST讀取腳本在同一資料夾；pywellen固定0.25.7，僅安裝在build內。
macOS模型編譯使用Homebrew lz4的CPATH及LIBRARY_PATH，未改動工具或測試預期來跳過檢查。
7個實驗程式已分別以rv32i與rv32im_zicsr編譯通過；除了T2的report-div，其餘尚未執行。
新實驗加入MANIFEST後，先前完整test-programs紀錄仍是加入前的版本，不能說新程式已全數跑過。
