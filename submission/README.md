# 正式程式提交與附件狀態

本批使用既有Git身分；原預測與報告歷史保留。實際變更、來源SHA256與測試紀錄見 [manifest.json](manifest.json)。

## 提交範圍

工具修正與RTL／quiz實作已分別提交並推送；目前程式基準為 `69f9382`。
2026-12-15 本人重新完成 review，main CI 已通過。新舊 SHA 見 [commit-map.md](commit-map.md)。

| 範圍 | 變更內容 |
|---|---|
| T1（7檔） | fetch、decode、ALU、byte lane/sign extension、data bus、writeback與halt/retire欄位；修正SRA符號延伸 |
| T2（4檔） | M解碼、四種乘法、34/66cycle restoring divider、特殊案例、kill與response完成條件 |
| T3（3檔） | CSR操作/合法性/counters、CLINT、interrupt優先權、WFI與trap/commit；修正MTIP位元 |
| T4（5檔） | stage flush、hazard/forwarding、fetch在途請求、serialization、redirect/precise trap、memory請求只送一次；depth1索引修正 |
| T5（5檔） | AXI各通道握手、仲裁/DECERR、同步RAM回應保留、checker計數、VGA掃描/pixel pipeline/vblank swap |
| quiz（4檔，21函式） | arithmetic、sine/BF16、NN/遞迴DFS與instruction encoders；base RV32I與ABI檢查 |
| 新測試 | VGA邊界/pixel alignment/swap回歸；QR文字生成header編譯後byte-for-byte比較 |
| 工具 | notebook scanner辨識literal/comment，僅精確匹配原始未呼叫MyClass示例；QR_TEXT改用固定三位octal escape |

`AGENTS.md` 已恢復且與已推送版本相同；沒有提交刪除。原測試預期、golden images、ACT4測試數與review規則未修改。

## 測試紀錄的解讀

先前完整make test/lint、ISA、20個指定mutant、program/cosim、UART、ACT4與VGA/QR/shell紀錄仍保留。
本輪補跑腳本測試、格式檢查，以及加入8個report程式後的test-programs／rv32emu矩陣。
不把先前的紀錄說成本輪重新執行；manifest分開標記existing_record與fresh_run。

WaitStates.scala只額外套用scalafmt對齊；去除空白後與先前完整驗證的來源完全相同。
T1 quiz目前成本評分74.2/100，功能檢查通過不等於成本滿分或教師最終成績。

本輪原始紀錄在 `build/validation/submission-20261215/`；先前完整驗證在
`build/validation/completion-20261214/`；指定參數報告在 [reports](../reports/README.md)。
大型retire/FST等保留於本機build，manifest保存路徑與雜湊，沒有提交數百MB產物。

## Bootcamp提交附件

[bootcamp.patch](bootcamp.patch)是`make bootcamp-patch`重新產生的七檔patch，與先前驗證版本一致。
依repo README，這是各任務提交的一部分。重建需要相同pin的bootcamp來源與這份解答；
notebooks的完成狀態和實際執行驗證依自己的bootcamp clone處理，patch本身不代表notebooks全部執行過。
`.gitattributes`僅對這個生成的patch附件停用blank-at-eol檢查，以保留diff context與payload原始空白；
其他source與測試的whitespace規則不變。

## 本人 review 與 CI

本人已在終端機重新完成 `make review`，紀錄於 `69f9382`，並隨正常 pre-push hook 同步。
GitHub CI 的 review、history、hook tools 與彙總工作均通過；check-blanks 依 fork 規則跳過。
[main CI](https://github.com/ggyy0822/ca2026-mycpu/actions/runs/49533936002)
與 [CI 分支](https://github.com/ggyy0822/ca2026-mycpu/actions/runs/49533935929) 都成功。
後續若重寫提交，依課程工具重新檢查 review；答案由本人輸入，不由助理代寫或輸入。

## 正式繳交附件

從 repo root 執行 `python3 submission/package.py`，產生本機資料夾
`build/submission/20261215/`：一般資料 ZIP、原始波形 ZIP、清單與 SHA256。
兩包解壓至同一目錄後，保留報告的相對路徑。封裝逐檔檢查既有 manifest 的雜湊，
只複製原始資料，不重新量測、不修改 stamp。大型 ZIP 不納入 Git。
CSV 與 ACT4 summary 收錄原檔；測試清單區分歷史紀錄、本輪補跑與預期失敗的 mutant。

正式入口仍需依 handout 建立每任務 HackMD、附測試與 CSV，並由本人核對每任務至少兩個
exercise 的逐週期解釋。附件整理不代表已向課程送出，也不代表 notebook 全部執行完成。
