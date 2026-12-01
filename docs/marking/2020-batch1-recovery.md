# 2020首批評分參考：執行環境中斷恢復點

本文件保留中斷時的原始紀錄；後續恢復、驗證與發布狀態以2020-complete-reference-review.md為準。

2026-12-02；基準main 351fd82f8a0253855ad0fbcdeaadb89f0aab551d。執行環境在準備提交時失去連線，exec-server recovery timed out，隨後狀態unavailable。2020網站修改尚未提交或發布；不要對外宣稱已上線。此文件透過GitHub連線獨立保存恢復資訊，不改網站程式。

## 已完成及驗證

本地完成2020第8–10題17分的第二組定稿與原客觀答案收錄，建立參考庫、轉錄、audit、純文字、重建腳本及教師匯出接入。共28份原例：第8(iv)9份、第8(v)9份、第10題10份。曾完整執行測試411項全部通過。其後只追加定稿／獨立核卷樣本範圍註記、進度文件及README，重建並重跑測試的程序已結束，但讀取最終測試日誌及git ls-remote時環境斷線；恢復後須讀回日誌或重跑必要驗證，不能把最後發布驗收當已完成。git diff --check在最後已完成的命令中未報錯。

工作目錄：/workspace/scratch/802915987ed8/ReadingCoach。先檢查現存工作樹，不可直接覆寫或重置；未提交的本地檔案可能仍在。sources2020在上層。若scratch遺失，依下述來源及規則重建，原PDF為原生文字，毋須重做OCR。

## 本地新增檔

- scripts/build-2020-marking-reference.py
- dist/dse2020-marking-reference.js（UMD全域ReadingCoachMarking2020）
- dist/marking/2020/reference-text.txt
- docs/marking/transcripts/2020-batch1.json
- docs/marking/dse2020-complete-reference-audit.json
- docs/marking/2020-complete-reference-review.md
- tests/dse2020-complete-reference.test.cjs

修改：dist/exam-export.js、dist/self-study-app.js、index.html、dist/index.html、README.md；依賴順序測試tests/dse2024.test.cjs及tests/year-access.test.cjs；tests/dse2021/2022/2023-complete-reference.test.cjs版本參數；tests/dse2024-complete-reference.test.cjs容許2020版本。所有新依賴版本20261202-2020-reference-batch1。未改學生題目、原學習答案或其他年份參考庫。

## 確定來源及盤點

2020根資料夾：1K3qnf1WLWaHv59uCvxZ_3GA-YqbDU6Xx。

- 第二組定稿final2.pdf：1p5CCSmwkS6dN3Smd6tq6xmMXZFZNsEzv，16頁，原生PDF文字。
- 客觀答案objective.pdf：1rV5JAsiclKADHy9CoRF02mvSAEn29OIZ，1頁。
- 第一組定稿final1.pdf：1LARiGCR4wy4rAxsyHp8rRSM3M3149kbI，11頁，甲部，本批不採用。
- 第三組定稿（後批）：1M2LBiIe_N21E_m4JNj1Zx8wfuSpOSSGS。
- 第二組資料夾：1roiY66RIbAtrJSf0eG9wEFXflVsXe5fJ。
- 第二組樣本試卷：1QOtFAHbvTeJtYyAjmt805Ho7o6-Q-HGu（尚未轉錄）。
- 核分小組1頁表review-scores.pdf：189-BFXKfC1szsW0a38H53PubtsgndqOT（掃描，已視讀盤點，但尚未列作本批完成內容）。
- 早期第二組評卷稿：1fhAT7EKKEo0-e8UEfTheX3LWhBr5ZZUE（本批採較後定稿）。

核分表樣本A–F：8.4分數2、0、0、2、2、2；8.5分數3、1、3、1、2、3；10分數3、2、2、2、2、1。第13題F原印1有手改0，後批應保留修訂。不可把樣本A–F與定稿a–j視為同一套。獨立樣本與核分表留待補充批次，本批只宣稱第二組定稿及客觀答案完整。

## 轉錄重建方式

以PyMuPDF get_text('dict')及find_tables擷取。原稿實際PDF頁2是一般原則，頁3為第8題原則，頁4為第8題分類例表，頁5為第10題原則及例表，頁6上半續第10題，以下已是第13題。

每頁正文以行中心點cy>=30且cy<=頁高-30、略過純頁碼；第6頁上限用search_for('13.')的最小y0減1。注意第6頁頂端續文約40點開始，不能用55點頁眉界線，否則漏掉e例首行。表格以儲存格邊界重建rowSpan/colSpan。以原正文獨立CJK字元Counter對比提取段落及表格文字，頁2、3、4、5及頁6上半五個範圍全相同；字序、分欄及跨頁另以原頁視讀確認。只記字元多重集合相符，不宣稱它能驗證字序。

第8題PDF頁4表格四欄：分題、正確3分、不完備1–2分、錯誤0分，兩資料列(iv)/(v)。各儲存格按行首a.至i.分割。保留原表rows及逐例examples，renderer以cards呈現examples，band含原分類及「逐點合計X分」，text照原文含逐點括註，comment明示「原稿未另列評語；逐點給分與括註見例文」。index用iv-a至iv-i及v-a至v-i，id含分題避免重複。

第10題PDF頁5表三欄，e例在中欄末尾中斷；頁6最上方續表中欄先接e例末句，然後f/g。先將同欄文字跨頁接合再按a.至j.切分，不能逐頁分例。e例sourcePages=[5,6]；f/g源第6頁，其餘第5頁。源續表rows保存為sourceContinuationRows/sourceContinuationPage供稽核，但不另渲染重複半例。

## 核對內容與原分數

第8題共9分。(i)1–2段，(ii)3–7/8段，(iii)8/9–12段，各1分。保留題幹、每題1分、X標示錯誤分組的規則。iv不受i錯答或未答影響。iv/v原則都是概括事件1分＋主題2分，所有主題方向及未編號示範答案都保留。

第8(iv)a–i逐點合計：[3,3,3,2,2,2,2,0,0]。
第8(v)a–i：[3,3,3,3,2,2,2,1,0]。
iv-h「夢見父親(1)…離家傷感(-1)」合為0，不可改1；iv-g原畫線「引入下文，回想寡言的父親掛念大陸老家。」另記sourceUnderlines，原文未另標扣分，不自行扣。iv準則列迷惑/迷惘/好奇欠準確，但a原例的原因句「好奇父親為何出現在夢中」仍1分，e迷茫0，原則及原例均照錄不代改。兩個分題共18份，不能只保留各分數一份。

第9題：(i)C、(ii)D，各2分，共4分。與原客觀答案和既有題目一致。

第10題共4分：在世時寡言使子女不敢發問/親近而隔閡2分；離世時突然無遺言/夢中亦不說話，使了解機會永久失去、遺憾不可彌補2分。第9(ii)錯答或未答仍評改。保留全部原則及未編號示範答案。
a–j合計：[4,4,3,2,1,2,1,0,0,0]。
b「嚴厲可怕」原標不準確仍列正確4分，照錄；c「未見無法彌補之意」、d不準確及0分等評註都在例文，不另編AI評語。e跨頁必須完整接到「也沒有任何交代，令作者嘆息沒有珍惜與父親談天及相聚的時光(1)」。

## 參考庫及驗證設定

2020庫status='partial'、sourceFormat='text'、wordAvailable=false、completedQuestions=[8,9,10]、pendingQuestions=[11..23]、scope乙部8–10題17分；generalPrinciples採第二組定稿PDF頁2，並明示本批8、10題適用。question entry含blocks/examples及三種空source page arrays。來源hash、來源PDF頁數及bytes隨庫記錄。verification.sourceTextLayer=true，method為native extraction + independent CJK multiset + visual review，numberedLongExamples=28。audit coverage五個頁面範圍都bodyCJKMultisetMatches=true，images=0。版本化transcript保留累計data，audit記其SHA-256。

首批builder檢查若已有後批completedQuestions便拒絕覆寫，後批須合併。純文字依blocks逐段或逐例含band/text/comment輸出，無原頁圖片及Word。

exam-export UMD加入require('./dse2020-marking-reference.js')/ReadingCoachMarking2020，factory追加FULL20，REFERENCES末尾加入FULL20。兩入口在2021參考庫前載2020庫。UI保留2021–2026逐題核對與2021手寫兩處待辨說明，另說2020按批次補齊、2020–2023文字版/Word延後。依賴清單測試同步加入2020參考庫；2021/22/23預期cache版本更新到20261202-2020-reference-batch1，2024 regex接受202[0123]。

新增4項測試曾通過：18例分題及扣分/分組；Q10跨頁e、10例分數及Q9獨立；全部段落/例文/評註/band經HTML保留且每例唯一；部分年度完成/待核狀態、無圖/無Word、native coverage/hash/load order。全套411項通過（未做瀏覽器互動或列印版面）。

## 恢復後順序

1. 等環境確實ready再讀本地工作樹及git status；不要反覆重試unavailable executor。
2. 先保存/檢查仍在的未提交檔，fetch遠端最新但不能覆蓋本地工作。此checkpoint是唯一此輪已遠端保存的文件，網站程式未發布。
3. 讀tests-2020b1.log、git diff --check，必要時跑node --test tests/*.test.cjs；檢查題目與既有年份參考庫未改。
4. 將新增檔及改動逐檔commit；用GitHub blobs/tree/commit/update_ref發布（CLI無push credentials）。先檢查遠端head，expected_sha避免覆蓋他人。
5. 部署成功後以curl下載正式index、2020參考庫JS、reference-text及修改的exam-export/self-study-app，用SHA-256核對。若邊緣快取舊內容，以no-cache和新查詢重取，仍核對入口實用v參數。
6. 保存發布SHA/tree/check id及實際驗收狀態，再告知用戶。若環境仍不可用，只報已完成本地範圍和未發布限制。

下一批第11–12題（第三組定稿）；其後13–15、16–17、18–20、21–23，依實際頁量縮小。獨立樣本/核分表另作補充。用戶已授權持續收錄與發布，不必重新問批次確認；只保留轉換文字與表格、Word排版最後統一處理。
