# T4 Q1：修正後的 fetch-depth 假說與新診斷實驗預測

原筆記保持不變。指定wait3/2首次量測已完成：hpm6=131527，原估130527少1000。
FST顯示43509個3cycle I-wait burst，另有1000個1cycle burst；後者每次Proc8有兩個。
因此原「depth4足以在I_WAIT3維持每cycle一條」假說不成立，不能拿短暫6條連續retire當steady throughput證據。

從Fetch.scala推導：req在t接受，resp在t+w；Queue沒有flow，最快在t+w+1交ID。
req.valid只看register的outstanding+queue.count，不看當cycle的deq，因此該credit到t+w+2才可重新使用。
**一條/cycle的steady fetch需要depth>=w+2；w=3需要5，現有4不夠。**

新加report-fetch，128條連續nop，沒有中途branch、load/store或相依性。
這個診斷尚未執行，先提交推送本檔與程式。
預測I_WAIT3下有一個週期性空缺：四條供給後少一cycle，steady吞吐4/5。
128條NOP之間127個retire間距中，約31或32個間距為2（入口phase決定），其餘為1；
不能把marker、填管與最後freeze的開銷算入nop stream。
這是量測誤差後的新實驗預測，不是把第一次錯誤預測改成正確答案。
