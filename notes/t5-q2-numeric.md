# T5 Q2：RAM_WAIT=3 的數值估計（量測前）

原notes/t5-q2.md不修改；本檔於RAM_WAIT3首次量測前commit/push。
指定qrcode-table-Q、Forward、rv32im_zicsr；RAM_WAIT0 baseline hpm_cycles=1513668，
instret=825502、RAM loads=127552、stores=44420。
以退休fetch數近似實際fetch（未包含錯路fetch），並把I/D各延3cycle直接相加：
預測cycles≈1513668+3*(825502+127552+44420)=4506090，CPI≈5.458606。
這是簡化估計而非嚴格上界：I/D重疊會減少、錯路fetch會增加，兩者方向相反。
原筆記把未計入錯路fetch的式子叫上界並不嚴謹；保留原文，在此量測前修正用詞。
其餘event可因partition優先權重分配；實測由hpm6/hpm7及AR/R波形解釋誤差。
