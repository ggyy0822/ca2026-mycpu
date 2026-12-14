# T1 Q1 第二個 divider：量測前數值預測

原預測 notes/t1-q1.md 不修改。21的首次量測已在原預測ece3241推送後執行。
指定21量到cycles=instret=66214；STATUS失敗poll 4258 輪，每輪反組譯7條指令。
總輸出232 bytes；去除失敗輪詢後，固定指令模板36408條；
比SimCtrl33624多2784條固定UART helper/呼叫指令。

第二個divider選42。依UartTx state機，連續frame接受相隔10*d+1cycle；
8-entry FIFO非flow/pipe，enqueue次cycle才可dequeue，滿FIFO的STATUS當cycle仍為0。
以21 retire-log去掉失敗poll，保留其餘指令與字元順序，逐cycle排程TX與FIFO，
STATUS滿時插入7cycle重試；模型先重現21的66214與4258輪才預測42，沒有先跑42。

**預測42：cycles=108648，instret=108648，失敗poll=10320輪，硬體等待0cycle。**
這是由第一次量測與RTL時序推導的精確預測；若有差異，保留此檔，在reports/t1.md解釋。
推導程式與結果保存在build/reports/20261215/predict-uart42.py及uart42-forecast.json。
