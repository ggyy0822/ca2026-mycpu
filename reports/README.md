# 報告與預測狀態

學號 VX6152014；完成更新2026-12-15（Asia/Taipei）。助理協助整理，請本人核對並理解。

| 任務 | 本輪結果 | 報告 |
|---|---|---|
| T1 | UART21/42、小RAM fault與linker修正、400/1100 loops均已量測 | [三題報告](t1.md) |
| T2 | 指定QR文字與latency34/66、LOOPS1600、libgcc及單次除法波形 | [三題報告](t2.md) |
| T3 | 自訂division被中斷、tick52與完整cosim、counter freeze比較 | [三題報告](t3.md) |
| T4 | wait3/2、三variant hazard/serialization、128-NOP depth診斷 | [三題報告](t4.md) |
| T5 | 指定L/兩variant、Q/RAM_WAIT3、VGA palette與RAM store波形 | [三題報告](t5.md) |

所有15題都有推導、實測、比較與證據連結；錯誤預測與時間順序限制均明列，不能保證教師採認為滿分。
本輪32個主要build/run命令中31個正常成功、1個小RAM fault如預期；另外完成3次波形/診斷run與其build。
兩份指定benchmark CSV各10筆，exit0與partition逐筆通過；84項結果、輸出、預測雜湊及交易延遲檢查通過。

## 已完成的提交與推送順序

- `ece3241`：15份原預測與7個實驗程式。
- `618ee3d`：T2初次量測報告與證據；這兩個提交經本人明確授權後推送。
- `d7be1d8`：由首次UART與baseline數出的補充數值預測，先push才跑42、T4 wait3/2、T5 RAM_WAIT3。
- `c401c3a`：定位T4誤差後的新fetch-depth假說與report-fetch，先push才跑128-NOP診斷。
- 其後提交：其餘量測與報告。原預測內容與量測 stamp 均保留；其後訊息修正造成的 SHA 變化見 [提交對照](../submission/commit-map.md)。

所有推送均為本人fork `https://github.com/ggyy0822/ca2026-mycpu.git` 的 `main`，保留正常hooks與Change-Id chain。
上述段落記錄量測當時的推送順序。其後工具與 RTL／quiz 已正式提交、推送，
目前程式基準為 `69f9382`，本人 review 與 [main CI](https://github.com/ggyy0822/ca2026-mycpu/actions/runs/49533936002) 均通過。
`AGENTS.md` 沒有刪除。舊證據中的 SHA 不改寫，以 [提交對照](../submission/commit-map.md) 查找現行歷史。

## 預測比較與限制

- UART42精確符合108648；T4 D-wait精確符合193006；T3 counter事件與freeze+1符合；device每store多1cycle符合。
- T4原depth4假說錯誤，改用新實驗驗證depth至少w+2：w3需5，現有4呈現4/5吞吐。
  保留原錯誤預測，後補假說與測試有獨立、正確的先後次序。
- T5 Q2的粗估cycle偏高，報告以I/D/other事件差額解釋，不把實測填回事前筆記。
- **T5 Q1在2026-12-14 baseline已執行，首次量測前沒有推送預測。** 本輪重跑不能回補第一次時間順序，須本人向老師說明。
- T3 Q2原預測只有WFI局部的數值估計，未給精確whole-run cycle；報告明列這項品質限制及估計誤差。
- T2初次量測時預測僅本機commit，因其README沒有其他任務的先push條文，當時僅執行T2；目前預測已推送。

## 重現與證據

- 原始大檔：[build/reports/20261215](../build/reports/20261215/)，包括真實命令、開始時間、退出碼、retire-log、FST及obs。
- 可隨報告提交的小型資料：[evidence](evidence/)，含逐cycle CSV、計數JSON、兩份指定benchmark CSV。
- 原始預測雜湊：[prediction-sha256.json](evidence/prediction-sha256.json)；最新全部預測：[all-predictions.json](evidence/all-predictions.json)。
- 原始產物雜湊：[artifact-manifest.json](evidence/artifact-manifest.json)；執行清單：[measurement-plan.json](measurement-plan.json)。
- 分析程式：[tools](tools/)，從repo root執行；不改寫notes。FST reader固定pywellen0.25.7，只裝於build。
- macOS模型使用Homebrew lz4的CPATH/LIBRARY_PATH；首次sbt cache權限錯誤保留為sandbox-failure log，後續以必要權限重跑。

實測當時使用工作樹中 RTL／quiz 修正，stamp 如實帶 `+`；這些來源後來已提交於 `69f9382`。
歷史報告提交本身仍不是完整的已修正模型來源快照，應配合正式程式基準及來源 manifest 重建。
原始 stamp 不改寫。既有 full make test/lint、mutant 與 ACT4 紀錄沿用，不宣稱本次全部重新執行。
一般附件與原始證據可用 `python3 submission/package.py` 封裝；輸出見 `build/submission/20261215/`。

## 需要本人處理

1. 親自理解與核對所有推導，特別是保留的錯誤預測及修正理由，準備現場答辯。
2. 向老師確認T5 Q1第一次量測前缺預測的採認方式；T3 Q2原粗估的限制也已明列，不能聲稱原先有精確預測。
3. 每任務依 handout 建立正式 HackMD，確認至少兩個 exercise 有本人可解釋的波形或 retire-log 摘錄。
   ZIP 內的本機資料需上傳到課程允許的位置，確認讀者可存取；目前未代為送出或聯絡教師。
4. 本人已選擇沿用現有 Git 身分，重新 review、Actions 啟用與 CI 驗證均完成。
   現場答辯仍依課程規定離線、無助理或筆記完成。
5. Bootcamp patch 已附，但 notebook 的完成與執行狀態仍需本人確認。
6. 確認課程實際繳交入口、期限及附件大小限制；原始波形包較大，可依允許方式另附。
