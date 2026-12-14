# 正式程式提交準備

本批使用既有Git身分；原預測與報告歷史保留。實際變更、來源SHA256與測試紀錄見 [manifest.json](manifest.json)。

## 提交範圍

工具修正與RTL／quiz實作分成兩個本機提交，方便獨立檢查。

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

`AGENTS.md`原本就有的刪除留在工作樹，沒有納入這批提交。原測試預期、golden images、ACT4測試數與review規則未修改。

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

## 本人review

先建立實作commit，才由原版 `make review` 對HEAD挑選兩題。選題不由助理更改。
每題用本人自己的話回答，至少20 words（每個中文字算一個），並包含題目周圍的signal/register/label名稱。
答案由正常指令驗證並記錄到`refs/notes/mycpu-review`；review通過前保持本機提交待審狀態。

若要在聊天中作答，助理只把本人提供的原文送入終端機，不代寫答案或手工建立review note。
也可自行在repo root執行`make review`，每題用單獨一行`.`結束。
