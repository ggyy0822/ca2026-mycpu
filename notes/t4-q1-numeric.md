# T4 Q1：baseline 計數與指定 wait-state 的數值預測

原始notes/t4-q1.md保持不變。本檔在指定I_WAIT=3/D_WAIT=2第一次執行前另commit/push。
原始預測ece3241已先push；依題目允許的default baseline重新取得retire-log。
相同rv32im_zicsr、500 loops、Forward，hpm region為cycle[16598,358185)：
instret=243041，taken redirects=43509，RAM loads=58000，stores=38503。

WaitStates RAM每access延後2cycle，故 **hpm7=2*96503=193006**。
fetchDepth4，I_WAIT3，straight-line需要depth>=3+1=4，因此可每cycle供一條。
沿用原預測的redirect近似：**hpm6≈3*43509=130527**。
先忽略stall互相遮蔽，baseline event1=0,event4=11500,event5=87018,event8=28，
預測hpm_cycles≈665120，
預測hpm CPI≈2.736658。
I-side推估是近似，量測後逐事件比較，不改寫此檔來冒充準確。
數值由build/reports/20261215/derive-baseline-counts.py重建，baseline-counts.json保留結果。
